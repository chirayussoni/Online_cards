from django.urls import path
from . import views

app_name = "letter"

urlpatterns = [
    path("", views.index, name="index"),
    path("api/heart-click/", views.api_heart_click, name="api_heart_click"),
    path(
    "love/<str:slug>/heart/",
    views.heart_click,
    name="heart_click"
),
    path("api/upload-media/", views.api_upload_media, name="api_upload_media"),
]
