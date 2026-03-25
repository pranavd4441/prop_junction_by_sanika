from django.urls import path
from .views import PropertySearchView

urlpatterns = [
    path('search/', PropertySearchView.as_view(), name='property-search'),
]