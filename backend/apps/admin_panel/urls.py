from django.urls import path
from .views import (
    AdminUserListView, AdminUserBlockView,
    AdminRequestListView, AdminRequestDeleteView,
    AdminStatsView
)

urlpatterns = [
    path('users/', AdminUserListView.as_view(), name='admin-users'),
    path('users/<int:pk>/block/', AdminUserBlockView.as_view(), name='admin-user-block'),
    path('requests/', AdminRequestListView.as_view(), name='admin-requests'),
    path('requests/<int:pk>/', AdminRequestDeleteView.as_view(), name='admin-request-manage'),
    path('stats/', AdminStatsView.as_view(), name='admin-stats'),
]
