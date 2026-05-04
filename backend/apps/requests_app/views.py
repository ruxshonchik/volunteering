from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter

from .models import Request
from .serializers import RequestCreateSerializer, RequestListSerializer, RequestDetailSerializer
from .filters import RequestFilter
from apps.users.permissions import IsQariya, IsVoluntyor, IsQariyaOrAdmin, IsVoluntoyorOrAdmin

def success(data=None, message="OK", code=200):
    return Response({"success": True, "data": data, "message": message}, status=code)


def error(message="Xatolik", code=400):
    return Response({"success": False, "error": message, "code": code}, status=code)


class RequestPagination(PageNumberPagination):
    page_size = 15
    page_size_query_param = 'limit'
    max_page_size = 100


class RequestListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        qs = Request.objects.select_related('qariya', 'voluntyor').all()

        if user.rol == 'voluntyor':
            qs = qs.filter(holati='kutilmoqda')
        elif user.rol == 'qariya':
            qs = qs.filter(qariya=user)

        # Filter
        f = RequestFilter(request.GET, queryset=qs)
        qs = f.qs

        # Search by tuman from query params
        tuman = request.GET.get('tuman')
        if tuman:
            qs = qs.filter(tuman__icontains=tuman)

        turi = request.GET.get('turi')
        if turi:
            qs = qs.filter(turi=turi)

        paginator = RequestPagination()
        page = paginator.paginate_queryset(qs, request)
        serializer = RequestListSerializer(page, many=True, context={'request': request})
        return paginator.get_paginated_response({"success": True, "data": serializer.data})

    def post(self, request):
        if request.user.rol != 'qariya':
            return error("Faqat qariyalar so'rov yubora oladi.", 403)
        serializer = RequestCreateSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            return Response({"success": False, "error": serializer.errors, "code": 400},
                            status=status.HTTP_400_BAD_REQUEST)
        sorov = serializer.save()
        return success(
            RequestDetailSerializer(sorov, context={'request': request}).data,
            "So'rov yuborildi.", 201
        )


class RequestDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk):
        try:
            return Request.objects.select_related('qariya', 'voluntyor').get(pk=pk)
        except Request.DoesNotExist:
            return None

    def get(self, request, pk):
        sorov = self.get_object(pk)
        if not sorov:
            return error("So'rov topilmadi.", 404)
        return success(RequestDetailSerializer(sorov, context={'request': request}).data)

    def delete(self, request, pk):
        sorov = self.get_object(pk)
        if not sorov:
            return error("So'rov topilmadi.", 404)
        if request.user.rol not in ['admin'] and sorov.qariya != request.user:
            return error("Ruxsat yo'q.", 403)
        if sorov.holati == 'qabul_qilindi':
            return error("Qabul qilingan so'rovni o'chirib bo'lmaydi.", 400)
        sorov.delete()
        return success(message="So'rov o'chirildi.")


class AcceptRequestView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        if request.user.rol != 'voluntyor':
            return error("Faqat voluntyorlar so'rovni qabul qila oladi.", 403)
        try:
            sorov = Request.objects.get(pk=pk, holati='kutilmoqda')
        except Request.DoesNotExist:
            return error("So'rov topilmadi yoki allaqachon qabul qilingan.", 404)
        sorov.voluntyor = request.user
        sorov.holati = 'qabul_qilindi'
        sorov.save()
        return success(
            RequestDetailSerializer(sorov, context={'request': request}).data,
            "So'rov qabul qilindi."
        )


class CompleteRequestView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        if request.user.rol != 'voluntyor':
            return error("Faqat voluntyorlar bajarildi deb belgilaydi.", 403)
        try:
            sorov = Request.objects.get(pk=pk, holati='qabul_qilindi', voluntyor=request.user)
        except Request.DoesNotExist:
            return error("So'rov topilmadi yoki siz qabul qilmagan.", 404)
        sorov.holati = 'bajarildi'
        sorov.save()
        return success(
            RequestDetailSerializer(sorov, context={'request': request}).data,
            "So'rov bajarildi deb belgilandi."
        )


class MyRequestsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.rol == 'qariya':
            qs = Request.objects.filter(qariya=user).select_related('voluntyor')
        elif user.rol == 'voluntyor':
            qs = Request.objects.filter(voluntyor=user).select_related('qariya')
        else:
            return error("Bu yo'l faqat qariya va voluntyorlar uchun.", 403)

        serializer = RequestListSerializer(qs, many=True, context={'request': request})
        return success(serializer.data)


class AcceptedRequestsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.rol != 'voluntyor':
            return error("Faqat voluntyorlar uchun.", 403)
        qs = Request.objects.filter(
            voluntyor=request.user, holati__in=['qabul_qilindi', 'bajarildi']
        ).select_related('qariya')
        serializer = RequestListSerializer(qs, many=True, context={'request': request})
        return success(serializer.data)


class CancelRequestView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        try:
            if request.user.rol == 'qariya':
                sorov = Request.objects.get(pk=pk, qariya=request.user, holati='kutilmoqda')
            else:
                return error("Ruxsat yo'q.", 403)
        except Request.DoesNotExist:
            return error("So'rov topilmadi.", 404)
        sorov.holati = 'bekor'
        sorov.save()
        return success(message="So'rov bekor qilindi.")
