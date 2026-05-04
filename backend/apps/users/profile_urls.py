from django.urls import path
from .views import ProfileView, UserDetailView
from .upload_views import RasmYuklashView

urlpatterns = [
    path('profile/', ProfileView.as_view(), name='profile'),
    path('upload/', RasmYuklashView.as_view(), name='rasm-yuklash'),
    path('<int:pk>/', UserDetailView.as_view(), name='user-detail'),
]
