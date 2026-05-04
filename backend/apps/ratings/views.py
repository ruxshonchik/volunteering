from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.db.models import Avg
from drf_spectacular.utils import extend_schema, OpenApiExample

from .models import Rating
from .serializers import RatingCreateSerializer, RatingSerializer
from apps.users.models import User


def success(data=None, message="OK", code=200):
    return Response({"success": True, "data": data, "message": message}, status=code)


def error(message="Xatolik", code=400):
    return Response({"success": False, "error": message, "code": code}, status=code)


@extend_schema(tags=["Baholar"])
class RatingCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Voluntyorga baho berish (faqat Qariya)",
        request=RatingCreateSerializer,
        responses={201: RatingSerializer},
        examples=[OpenApiExample("Misol", value={"sorov_id": 1, "yulduz": 5, "izoh": "Juda yaxshi!"})]
    )
    def post(self, request):
        serializer = RatingCreateSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            return Response({"success": False, "error": serializer.errors, "code": 400},
                            status=status.HTTP_400_BAD_REQUEST)
        baho = serializer.save()
        return success(RatingSerializer(baho).data, "Baho berildi.", 201)


@extend_schema(tags=["Baholar"])
class VolunteerRatingView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(summary="Voluntyor reytingi va baholari", responses={200: RatingSerializer(many=True)})
    def get(self, request, pk):
        try:
            voluntyor = User.objects.get(pk=pk, rol='voluntyor')
        except User.DoesNotExist:
            return error("Voluntyor topilmadi.", 404)

        baholar = Rating.objects.filter(voluntyor=voluntyor).order_by('-created_at')
        ortacha = baholar.aggregate(avg=Avg('yulduz'))['avg']

        return success({
            "voluntyor_id": voluntyor.id,
            "voluntyor_ism": voluntyor.ism,
            "ortacha_baho": round(ortacha, 1) if ortacha else None,
            "jami_baholar": baholar.count(),
            "baholar": RatingSerializer(baholar, many=True).data,
        })
