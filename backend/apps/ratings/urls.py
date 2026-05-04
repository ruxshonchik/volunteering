from django.urls import path
from .views import RatingCreateView, VolunteerRatingView

urlpatterns = [
    path('', RatingCreateView.as_view(), name='rating-create'),
    path('volunteer/<int:pk>/', VolunteerRatingView.as_view(), name='volunteer-rating'),
]
