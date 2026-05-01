"""URL configuration for the dashboard app."""

from django.urls import path

from . import views

urlpatterns = [
    path('stats/', views.DashboardStatsView.as_view(), name='dashboard-stats'),
    path('statistiques/', views.DashboardStatsView.as_view(), name='dashboard-statistiques'),
]
