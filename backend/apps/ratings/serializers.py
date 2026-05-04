from rest_framework import serializers
from .models import Rating
from apps.requests_app.models import Request


class RatingCreateSerializer(serializers.ModelSerializer):
    sorov_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Rating
        fields = ['sorov_id', 'yulduz', 'izoh']

    def validate(self, data):
        user = self.context['request'].user
        if user.rol != 'qariya':
            raise serializers.ValidationError("Faqat qariyalar baho bera oladi.")

        try:
            sorov = Request.objects.get(
                id=data['sorov_id'],
                qariya=user,
                holati='bajarildi'
            )
        except Request.DoesNotExist:
            raise serializers.ValidationError({"sorov_id": "So'rov topilmadi yoki bajarilmagan."})

        if hasattr(sorov, 'baho'):
            raise serializers.ValidationError("Bu so'rovga allaqachon baho berilgan.")

        if not sorov.voluntyor:
            raise serializers.ValidationError({"sorov_id": "Bu so'rovda voluntyor yo'q."})

        data['sorov'] = sorov
        data['voluntyor'] = sorov.voluntyor
        return data

    def create(self, validated_data):
        validated_data.pop('sorov_id')
        validated_data['qariya'] = self.context['request'].user
        return Rating.objects.create(**validated_data)


class RatingSerializer(serializers.ModelSerializer):
    qariya_ism = serializers.CharField(source='qariya.ism', read_only=True)
    voluntyor_ism = serializers.CharField(source='voluntyor.ism', read_only=True)

    class Meta:
        model = Rating
        fields = ['id', 'sorov_id', 'qariya_ism', 'voluntyor_ism', 'yulduz', 'izoh', 'created_at']
