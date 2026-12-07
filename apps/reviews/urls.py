from django.urls import path

from apps.reviews.views import (
    ReviewCreateView,
    ReviewListView,
)


urlpatterns = [
    path(
        "",
        ReviewCreateView.as_view(),
        name="review-create",
    ),
    path(
        "listing/<int:listing_id>/",
        ReviewListView.as_view(),
        name="review-list",
    ),
]
