from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("api/stats/", views.api_stats),
    path("api/top-stations/", views.api_top_stations),
    path("api/capacity-commune/", views.api_capacity_commune),
    path("api/bike-types/", views.api_bike_types),
    path("api/out-of-service/", views.api_out_of_service),
    path("api/streaming/", views.api_streaming),
]
