from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.db.models import Count, Q, Avg
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.openapi import OpenApiTypes

from apps.users.models import User
from apps.users.serializers import UserProfileSerializer
from apps.users.permissions import IsAdmin
from apps.requests_app.models import Request
from apps.requests_app.serializers import RequestListSerializer
from apps.ratings.models import Rating


def success(data=None, message="OK", code=200):
    return Response({"success": True, "data": data, "message": message}, status=code)


def error(message="Xatolik", code=400):
    return Response({"success": False, "error": message, "code": code}, status=code)


@extend_schema(tags=["Admin"])
class AdminUserListView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @extend_schema(
        summary="Barcha foydalanuvchilar (Admin)",
        parameters=[
            OpenApiParameter("rol", OpenApiTypes.STR, description="qariya | voluntyor | admin"),
            OpenApiParameter("faol", OpenApiTypes.BOOL, description="true | false"),
        ],
        responses={200: UserProfileSerializer(many=True)}
    )
    def get(self, request):
        rol = request.GET.get('rol')
        faol = request.GET.get('faol')
        qs = User.objects.all().order_by('-created_at')
        if rol:
            qs = qs.filter(rol=rol)
        if faol is not None:
            qs = qs.filter(faol=(faol.lower() == 'true'))
        serializer = UserProfileSerializer(qs, many=True, context={'request': request})
        return success(serializer.data)


@extend_schema(tags=["Admin"])
class AdminUserBlockView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @extend_schema(summary="Foydalanuvchini blokla / faollashtir (Admin)")
    def patch(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return error("Foydalanuvchi topilmadi.", 404)
        if user.rol == 'admin':
            return error("Admin akkauntini bloklab bo'lmaydi.", 403)
        user.faol = not user.faol
        user.save()
        holat = "faollashtirildi" if user.faol else "bloklandi"
        return success({"faol": user.faol}, f"Foydalanuvchi {holat}.")


@extend_schema(tags=["Admin"])
class AdminRequestListView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @extend_schema(
        summary="Barcha so'rovlar (Admin)",
        parameters=[
            OpenApiParameter("holati", OpenApiTypes.STR, description="kutilmoqda | qabul_qilindi | bajarildi | bekor"),
            OpenApiParameter("turi", OpenApiTypes.STR, description="dori | shifokor | dokon | suhbat | boshqa"),
        ],
        responses={200: RequestListSerializer(many=True)}
    )
    def get(self, request):
        holati = request.GET.get('holati')
        turi = request.GET.get('turi')
        qs = Request.objects.select_related('qariya', 'voluntyor').all().order_by('-created_at')
        if holati:
            qs = qs.filter(holati=holati)
        if turi:
            qs = qs.filter(turi=turi)
        serializer = RequestListSerializer(qs, many=True, context={'request': request})
        return success(serializer.data)


@extend_schema(tags=["Admin"])
class AdminRequestDeleteView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @extend_schema(summary="So'rovni yopish (Admin)")
    def patch(self, request, pk):
        try:
            sorov = Request.objects.get(pk=pk)
        except Request.DoesNotExist:
            return error("So'rov topilmadi.", 404)
        sorov.holati = 'bekor'
        sorov.save()
        return success(message="So'rov yopildi.")

    @extend_schema(summary="So'rovni o'chirish (Admin)")
    def delete(self, request, pk):
        try:
            sorov = Request.objects.get(pk=pk)
        except Request.DoesNotExist:
            return error("So'rov topilmadi.", 404)
        sorov.delete()
        return success(message="So'rov o'chirildi.")


@extend_schema(tags=["Admin"])
class AdminStatsView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @extend_schema(summary="Statistika (Admin)")
    def get(self, request):
        sorovlar = Request.objects.aggregate(
            jami=Count('id'),
            kutilmoqda=Count('id', filter=Q(holati='kutilmoqda')),
            qabul_qilindi=Count('id', filter=Q(holati='qabul_qilindi')),
            bajarildi=Count('id', filter=Q(holati='bajarildi')),
            bekor=Count('id', filter=Q(holati='bekor')),
        )
        foydalanuvchilar = User.objects.aggregate(
            jami=Count('id'),
            qariyalar=Count('id', filter=Q(rol='qariya')),
            voluntyorlar=Count('id', filter=Q(rol='voluntyor')),
            faol_voluntyorlar=Count('id', filter=Q(rol='voluntyor', faol=True)),
            bloklangan=Count('id', filter=Q(faol=False)),
        )
        ortacha_baho = Rating.objects.aggregate(avg=Avg('yulduz'))['avg']
        return success({
            "sorovlar": sorovlar,
            "foydalanuvchilar": foydalanuvchilar,
            "baholar": {
                "jami": Rating.objects.count(),
                "ortacha": round(ortacha_baho, 1) if ortacha_baho else None,
            }
        })
