import io
import os
import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

TEMP_MEDIA = tempfile.mkdtemp()


def make_image(name="pic.png", fmt="PNG", size=(800, 500), mode="RGB", color="red"):
    buf = io.BytesIO()
    Image.new(mode, size, color).save(buf, format=fmt)
    return SimpleUploadedFile(name, buf.getvalue(), content_type=f"image/{fmt.lower()}")


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class ProfileImageTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.user = User.objects.create_user("alice", password="pw-12345-xyz")
        self.client.login(username="alice", password="pw-12345-xyz")

    def upload(self, f):
        return self.client.post(reverse("upload_avatar"), {"avatar": f}, follow=True)

    def test_signup_creates_profile(self):
        self.client.logout()
        self.client.post(reverse("signup"), {
            "username": "bob", "password1": "Str0ng-pass-99", "password2": "Str0ng-pass-99"})
        self.assertTrue(User.objects.get(username="bob").profile)

    def test_upload_is_resized_to_square_jpeg(self):
        self.upload(make_image())
        profile = User.objects.get(username="alice").profile
        self.assertTrue(profile.avatar.name.startswith(f"avatars/user_{self.user.pk}/"))
        with Image.open(profile.avatar.path) as img:
            self.assertEqual(img.size, (400, 400))
            self.assertEqual(img.format, "JPEG")

    def test_transparent_png_is_accepted(self):
        self.upload(make_image(mode="RGBA", color=(255, 0, 0, 0)))
        self.assertTrue(User.objects.get(username="alice").profile.avatar)

    def test_rejects_non_image(self):
        bad = SimpleUploadedFile("evil.png", b"this is not an image", content_type="image/png")
        r = self.upload(bad)
        self.assertFalse(User.objects.get(username="alice").profile.avatar)
        self.assertContains(r, "valid image")

    @override_settings(MAX_AVATAR_SIZE=100)
    def test_rejects_oversized_file(self):
        r = self.upload(make_image())
        self.assertFalse(User.objects.get(username="alice").profile.avatar)
        self.assertContains(r, "too large")

    def test_rejects_unsupported_format(self):
        r = self.upload(make_image(name="p.bmp", fmt="BMP"))
        self.assertFalse(User.objects.get(username="alice").profile.avatar)
        self.assertContains(r, "Unsupported format")

    def test_replace_deletes_old_file(self):
        self.upload(make_image())
        old_path = User.objects.get(username="alice").profile.avatar.path
        self.upload(make_image(color="blue"))
        profile = User.objects.get(username="alice").profile
        self.assertNotEqual(profile.avatar.path, old_path)
        self.assertFalse(os.path.exists(old_path))
        self.assertTrue(os.path.exists(profile.avatar.path))

    def test_remove_deletes_file(self):
        self.upload(make_image())
        path = User.objects.get(username="alice").profile.avatar.path
        self.client.post(reverse("remove_avatar"))
        self.assertFalse(User.objects.get(username="alice").profile.avatar)
        self.assertFalse(os.path.exists(path))

    def test_deleting_user_deletes_file(self):
        self.upload(make_image())
        path = User.objects.get(username="alice").profile.avatar.path
        User.objects.get(username="alice").delete()
        self.assertFalse(os.path.exists(path))

    def test_login_required(self):
        self.client.logout()
        r = self.client.post(reverse("upload_avatar"), {"avatar": make_image()})
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login/", r["Location"])

    def test_upload_requires_post(self):
        self.assertEqual(self.client.get(reverse("upload_avatar")).status_code, 405)

    def test_users_cannot_touch_each_others_avatar(self):
        self.upload(make_image())
        alice_path = User.objects.get(username="alice").profile.avatar.path
        User.objects.create_user("carol", password="pw-12345-xyz")
        self.client.login(username="carol", password="pw-12345-xyz")
        self.client.post(reverse("remove_avatar"))
        self.assertTrue(os.path.exists(alice_path))

    def test_public_profile_page(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("public_profile", args=["alice"])).status_code, 200)
        self.assertEqual(self.client.get(reverse("public_profile", args=["nobody"])).status_code, 404)
