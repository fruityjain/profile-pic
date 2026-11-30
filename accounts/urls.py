from django.contrib.auth import views as auth_views
from django.shortcuts import redirect
from django.urls import path

from . import views

urlpatterns = [
    path("", lambda request: redirect("profile"), name="home"),
    path("signup/", views.signup, name="signup"),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),  # POST only
    path("profile/", views.profile, name="profile"),
    path("profile/avatar/", views.upload_avatar, name="upload_avatar"),
    path("profile/avatar/remove/", views.remove_avatar, name="remove_avatar"),
    path("profile/bio/", views.update_bio, name="update_bio"),
    path("u/<str:username>/", views.public_profile, name="public_profile"),
]
