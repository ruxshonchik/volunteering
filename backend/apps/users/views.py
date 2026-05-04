from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from django.utils import timezone

from .models import User
from .serializers import (
    RegisterSerializer, LoginSerializer, UserProfileSerializer,
    ForgotPasswordSerializer, ResetPasswordSerializer, ChangePasswordSerializer,
    UserShortSerializer
)

def success(data=None, message="OK", status_code=status.HTTP_200_OK):
    return Response({"success": True, "data": data, "message": message}, status=status_code)


def error(message="Xatolik", code=400):
    return Response({"success": False, "error": message, "code": code},
                    status=code)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"success": False, "error": serializer.errors, "code": 400},
                            status=status.HTTP_400_BAD_REQUEST)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return success({
            "user": UserProfileSerializer(user, context={'request': request}).data,
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }, "Ro'yxatdan muvaffaqiyatli o'tildi.", status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"success": False, "error": serializer.errors, "code": 400},
                            status=status.HTTP_400_BAD_REQUEST)
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        return success({
            "user": UserProfileSerializer(user, context={'request': request}).data,
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }, "Tizimga kirish muvaffaqiyatli.")


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            if not refresh_token:
                return error("Refresh token taqdim etilmadi.", 400)
            token = RefreshToken(refresh_token)
            token.blacklist()
            return success(message="Tizimdan chiqildi.")
        except TokenError:
            return error("Token yaroqsiz yoki allaqachon bekor qilingan.", 400)


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return success(UserProfileSerializer(request.user, context={'request': request}).data)


class ForgotPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"success": False, "error": serializer.errors, "code": 400},
                            status=status.HTTP_400_BAD_REQUEST)
        telefon = serializer.validated_data['telefon']
        user = User.objects.get(telefon=telefon)
        kod = user.generate_reset_code()
        return success({"telefon": telefon, "kod": kod}, "Tasdiqlash kodi yaratildi.")


class ResetPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"success": False, "error": serializer.errors, "code": 400},
                            status=status.HTTP_400_BAD_REQUEST)
        user = serializer.validated_data['user']
        user.set_password(serializer.validated_data['yangi_parol'])
        user.reset_code = None
        user.reset_code_expires = None
        user.save()
        return success(message="Parol muvaffaqiyatli yangilandi.")


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            return Response({"success": False, "error": serializer.errors, "code": 400},
                            status=status.HTTP_400_BAD_REQUEST)
        request.user.set_password(serializer.validated_data['yangi_parol'])
        request.user.save()
        return success(message="Parol yangilandi.")


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return success(UserProfileSerializer(request.user, context={'request': request}).data)

    def put(self, request):
        serializer = UserProfileSerializer(
            request.user, data=request.data, partial=True, context={'request': request}
        )
        if not serializer.is_valid():
            return Response({"success": False, "error": serializer.errors, "code": 400},
                            status=status.HTTP_400_BAD_REQUEST)
        serializer.save()
        return success(serializer.data, "Profil yangilandi.")


class UserDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            user = User.objects.get(pk=pk, faol=True)
        except User.DoesNotExist:
            return error("Foydalanuvchi topilmadi.", 404)
        return success(UserShortSerializer(user, context={'request': request}).data)
