from django.urls import path

from apps.listings.views import (
    ListingListCreateView,
    ListingDetailView,
    MyListingsView
)
from apps.listings.views import (
    SearchHistoryView,
    ListingViewHistoryView,
    PopularSearchView,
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
    path(
        "history/search/",
        SearchHistoryView.as_view(),
        name="search-history",
    ),
    path(
        "history/views/",
        ListingViewHistoryView.as_view(),
        name="view-history",
    ),
    path(
        "popular-searches/",
        PopularSearchView.as_view(),
        name="popular-searches",
    ),
]
