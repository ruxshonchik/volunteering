from django.urls import path
from .views import (
    RequestListCreateView, RequestDetailView,
    AcceptRequestView, CompleteRequestView,
    MyRequestsView, AcceptedRequestsView, CancelRequestView
)

urlpatterns = [
    path('', RequestListCreateView.as_view(), name='request-list'),
    path('my/', MyRequestsView.as_view(), name='my-requests'),
    path('accepted/', AcceptedRequestsView.as_view(), name='accepted-requests'),
    path('<int:pk>/', RequestDetailView.as_view(), name='request-detail'),
    path('<int:pk>/accept/', AcceptRequestView.as_view(), name='request-accept'),
    path('<int:pk>/complete/', CompleteRequestView.as_view(), name='request-complete'),
    path('<int:pk>/cancel/', CancelRequestView.as_view(), name='request-cancel'),
]
