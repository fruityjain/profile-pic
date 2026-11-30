from django import forms
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Profile

ALLOWED_FORMATS = {"JPEG", "PNG", "GIF", "WEBP"}


class SignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username",)


class AvatarForm(forms.Form):
    """Validates an uploaded image. A plain Form (not a ModelForm) so that
    submitting nothing is always an error, never 'keep the old file'."""

    avatar = forms.ImageField(
        widget=forms.FileInput(attrs={"accept": "image/png,image/jpeg,image/gif,image/webp"})
    )

    def clean_avatar(self):
        f = self.cleaned_data["avatar"]

        if f.size > settings.MAX_AVATAR_SIZE:
            limit = settings.MAX_AVATAR_SIZE // (1024 * 1024)
            raise forms.ValidationError(f"Image too large. Maximum size is {limit} MB.")

        # forms.ImageField already opened the file with Pillow; reuse that result
        fmt = f.image.format
        if fmt not in ALLOWED_FORMATS:
            raise forms.ValidationError("Unsupported format. Use JPEG, PNG, GIF or WebP.")

        if f.image.width * f.image.height > settings.MAX_AVATAR_PIXELS:
            raise forms.ValidationError("Image dimensions are too large.")

        return f


class BioForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["bio"]
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 3, "placeholder": "Tell people about yourself"}),
        }
