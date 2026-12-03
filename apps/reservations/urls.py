from django.urls import path

from apps.reservations.views import (
    ReservationListCreateView,
    ReservationActionView,
)


urlpatterns = [
    path(
        "",
        ReservationListCreateView.as_view(),
        name="reservation-list-create",
    ),
    path(
        "<int:pk>/confirm/",
        ReservationActionView.as_view(),
        {"action": "confirm"},
        name="reservation-confirm",
    ),
    path(
        "<int:pk>/reject/",
        ReservationActionView.as_view(),
        {"action": "reject"},
        name="reservation-reject",
    ),
    path(
        "<int:pk>/cancel/",
        ReservationActionView.as_view(),
        {"action": "cancel"},
        name="reservation-cancel",
    ),
]
