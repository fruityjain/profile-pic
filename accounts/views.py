from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import AvatarForm, BioForm, SignUpForm
from .image_utils import process_avatar


def signup(request):
    if request.user.is_authenticated:
        return redirect("profile")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome! Your account is ready. Add a profile picture below.")
        return redirect("profile")
    return render(request, "accounts/signup.html", {"form": form})


@login_required
def profile(request):
    """The logged-in user's own page: preview, upload, replace, remove, bio."""
    profile = request.user.profile
    return render(
        request,
        "accounts/profile.html",
        {
            "profile": profile,
            "avatar_form": AvatarForm(),
            "bio_form": BioForm(instance=profile),
        },
    )


@login_required
@require_POST
def upload_avatar(request):
    form = AvatarForm(request.POST, request.FILES)
    if form.is_valid():
        request.user.profile.set_avatar(process_avatar(form.cleaned_data["avatar"]))
        messages.success(request, "Profile picture updated.")
    else:
        for error in form.errors["avatar"]:
            messages.error(request, error)
    return redirect("profile")


@login_required
@require_POST
def remove_avatar(request):
    request.user.profile.remove_avatar()
    messages.success(request, "Profile picture removed.")
    return redirect("profile")


@login_required
@require_POST
def update_bio(request):
    form = BioForm(request.POST, instance=request.user.profile)
    if form.is_valid():
        form.save()
        messages.success(request, "Bio saved.")
    else:
        messages.error(request, "Bio must be 300 characters or fewer.")
    return redirect("profile")


def public_profile(request, username):
    """Anyone can view a user's public page (avatar + bio)."""
    user = get_object_or_404(User, username=username)
    return render(request, "accounts/public_profile.html", {"profile_user": user, "profile": user.profile})
