from django.urls import path, include

urlpatterns = [
    path("", include("velib_app.urls")),
]
