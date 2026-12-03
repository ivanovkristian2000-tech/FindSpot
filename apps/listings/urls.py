from django.urls import path

from apps.listings.views import (
    ListingListCreateView,
    ListingDetailView,
    MyListingsView
)


urlpatterns = [
    path(
        "",
        ListingListCreateView.as_view(),
        name="listing-list-create"
    ),
    path(
        "my/",
        MyListingsView.as_view(),
        name="my-listings"
    ),
    path(
        "<int:pk>/",
        ListingDetailView.as_view(),
        name="listing-detail"
    ),
]
