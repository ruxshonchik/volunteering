from rest_framework import serializers
from .models import Request
from apps.users.serializers import UserShortSerializer


class RequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Request
        fields = ['turi', 'tavsif', 'manzil', 'tuman', 'lat', 'lon', 'rasm']

    def create(self, validated_data):
        validated_data['qariya'] = self.context['request'].user
        return super().create(validated_data)


class RequestListSerializer(serializers.ModelSerializer):
    qariya = UserShortSerializer(read_only=True)
    voluntyor = UserShortSerializer(read_only=True)
    turi_display = serializers.CharField(source='get_turi_display', read_only=True)
    holati_display = serializers.CharField(source='get_holati_display', read_only=True)
    rasm_url = serializers.SerializerMethodField()

    class Meta:
        model = Request
        fields = [
            'id', 'qariya', 'voluntyor', 'turi', 'turi_display',
            'tavsif', 'manzil', 'tuman', 'lat', 'lon',
            'holati', 'holati_display', 'rasm', 'rasm_url', 'created_at', 'updated_at'
        ]

    def get_rasm_url(self, obj):
        return obj.rasm or None


class RequestDetailSerializer(RequestListSerializer):
    baho = serializers.SerializerMethodField()

    class Meta(RequestListSerializer.Meta):
        fields = RequestListSerializer.Meta.fields + ['baho']

    def get_baho(self, obj):
        try:
            b = obj.baho
            return {"yulduz": b.yulduz, "izoh": b.izoh}
        except Exception:
            return None
