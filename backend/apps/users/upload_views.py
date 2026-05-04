from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from drf_spectacular.utils import extend_schema
from drf_spectacular.openapi import OpenApiTypes
import drf_spectacular.openapi as openapi_module

from .imagekit import rasm_yuklash, imagekit_mavjudmi


@extend_schema(
    tags=["Profil"],
    summary="Rasm yuklash (ImageKit)",
    description="file — rasm fayli, folder — 'profiles' yoki 'requests'",
)
class RasmYuklashView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        fayl = request.FILES.get('file')
        if not fayl:
            return Response({"success": False, "error": "Fayl tanlanmadi.", "code": 400}, status=400)

        if fayl.size > 5 * 1024 * 1024:
            return Response({"success": False, "error": "Fayl 5MB dan katta.", "code": 400}, status=400)

        if not fayl.content_type.startswith('image/'):
            return Response({"success": False, "error": "Faqat rasm fayllari qabul qilinadi.", "code": 400}, status=400)

        folder = 'requests' if request.data.get('folder') == 'requests' else 'profiles'

        if imagekit_mavjudmi():
            url = rasm_yuklash(fayl, folder=folder)
            if not url:
                return Response({"success": False, "error": "Rasm yuklanmadi.", "code": 500}, status=500)
        else:
            # Dev rejimida — faylni local saqlaydi
            import os
            from django.conf import settings
            papka = os.path.join(settings.MEDIA_ROOT, folder)
            os.makedirs(papka, exist_ok=True)
            fayl_yoli = os.path.join(papka, fayl.name)
            with open(fayl_yoli, 'wb') as f:
                for chunk in fayl.chunks():
                    f.write(chunk)
            url = request.build_absolute_uri(f'/media/{folder}/{fayl.name}')

        # Profil rasmi bo'lsa — userga ham saqlash
        if folder == 'profiles':
            request.user.rasm = url
            request.user.save(update_fields=['rasm'])

        return Response({"success": True, "data": {"url": url}, "message": "Rasm yuklandi."}, status=200)
