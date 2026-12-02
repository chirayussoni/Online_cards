from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "letter"

urlpatterns = [
    # Legacy single-letter site
    path("", views.index, name="index"),
    path("api/heart-click/", views.api_heart_click, name="api_heart_click"),

    # Accounts
    path("register/", views.register_view, name="register"),
    path("login/", auth_views.LoginView.as_view(redirect_authenticated_user=True), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    # Letter management
    path("dashboard/", views.dashboard, name="dashboard"),
    path("letters/new/", views.create_letter, name="create_letter"),
    path("letters/<int:pk>/edit/", views.edit_letter, name="edit_letter"),
    path("letters/<int:pk>/publish/", views.toggle_publish, name="toggle_publish"),
    path("letters/<int:pk>/delete/", views.delete_letter, name="delete_letter"),
    path("letters/<int:pk>/media/", views.upload_letter_media, name="upload_letter_media"),
    path(
        "letters/<int:pk>/media/<int:media_id>/delete/",
        views.delete_letter_media,
        name="delete_letter_media"
    ),

    # Public letter pages
    path("love/<str:slug>/", views.public_letter, name="public_letter"),
    path("love/<str:slug>/heart/", views.heart_click, name="heart_click"),
]
