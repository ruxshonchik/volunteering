from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.db.models import Count, Q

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


class AdminUserListView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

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


class AdminUserBlockView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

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


class AdminRequestListView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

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


class AdminRequestDeleteView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def delete(self, request, pk):
        try:
            sorov = Request.objects.get(pk=pk)
        except Request.DoesNotExist:
            return error("So'rov topilmadi.", 404)
        sorov.delete()
        return success(message="So'rov o'chirildi.")

    def patch(self, request, pk):
        try:
            sorov = Request.objects.get(pk=pk)
        except Request.DoesNotExist:
            return error("So'rov topilmadi.", 404)
        sorov.holati = 'bekor'
        sorov.save()
        return success(message="So'rov yopildi.")


class AdminStatsView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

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

        baholar = Rating.objects.aggregate(
            jami=Count('id'),
        )
        from django.db.models import Avg
        ortacha_baho = Rating.objects.aggregate(avg=Avg('yulduz'))['avg']

        return success({
            "sorovlar": sorovlar,
            "foydalanuvchilar": foydalanuvchilar,
            "baholar": {
                "jami": baholar['jami'],
                "ortacha": round(ortacha_baho, 1) if ortacha_baho else None,
            }
        })
