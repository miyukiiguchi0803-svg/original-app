from django.urls import path
from .views import (
    ProductListView,
    OutfitRecommendationView,
    VirtualTryOnView,
)

urlpatterns = [
    path("products/", ProductListView.as_view(), name="product-list"),
    path("recommend/", OutfitRecommendationView.as_view(), name="outfit-recommend"),
    path("try-on/", VirtualTryOnView.as_view(), name="virtual-try-on"),
]