from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User


class RegisterSerializer(serializers.ModelSerializer):
    parol = serializers.CharField(write_only=True, min_length=6)
    parol_tasdiqlash = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['ism', 'telefon', 'parol', 'parol_tasdiqlash', 'rol', 'manzil', 'tuman']

    def validate_rol(self, value):
        if value == 'admin':
            raise serializers.ValidationError("Admin roli tashqaridan berilmaydi.")
        return value

    def validate(self, data):
        if data['parol'] != data['parol_tasdiqlash']:
            raise serializers.ValidationError({"parol_tasdiqlash": "Parollar mos kelmadi."})
        return data

    def create(self, validated_data):
        validated_data.pop('parol_tasdiqlash')
        parol = validated_data.pop('parol')
        user = User(**validated_data)
        user.set_password(parol)
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    telefon = serializers.CharField()
    parol = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(username=data['telefon'], password=data['parol'])
        if not user:
            raise serializers.ValidationError("Telefon yoki parol noto'g'ri.")
        if not user.faol:
            raise serializers.ValidationError("Akkauntingiz bloklangan.")
        data['user'] = user
        return data


class UserProfileSerializer(serializers.ModelSerializer):
    rasm_url = serializers.SerializerMethodField()
    ortacha_baho = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'ism', 'telefon', 'rol',
            'manzil', 'tuman', 'lat', 'lon', 'faol',
            'rasm', 'rasm_url', 'bio', 'ortacha_baho', 'created_at'
        ]
        read_only_fields = ['id', 'telefon', 'rol', 'faol', 'created_at', 'rasm_url', 'ortacha_baho']
        extra_kwargs = {'rasm': {'write_only': False}}

    def get_rasm_url(self, obj):
        return obj.rasm or None

    def get_ortacha_baho(self, obj):
        if obj.rol == 'voluntyor':
            baholar = obj.olingan_baholar.all()
            if baholar.exists():
                return round(sum(b.yulduz for b in baholar) / baholar.count(), 1)
        return None


class UserShortSerializer(serializers.ModelSerializer):
    rasm_url = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'ism', 'telefon', 'rol', 'tuman', 'rasm_url']

    def get_rasm_url(self, obj):
        return obj.rasm or None


class ForgotPasswordSerializer(serializers.Serializer):
    telefon = serializers.CharField()

    def validate_telefon(self, value):
        try:
            User.objects.get(telefon=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("Bu telefon raqam ro'yxatdan o'tmagan.")
        return value


class ResetPasswordSerializer(serializers.Serializer):
    telefon = serializers.CharField()
    kod = serializers.CharField(max_length=6)
    yangi_parol = serializers.CharField(min_length=6)

    def validate(self, data):
        from django.utils import timezone
        try:
            user = User.objects.get(telefon=data['telefon'])
        except User.DoesNotExist:
            raise serializers.ValidationError("Foydalanuvchi topilmadi.")

        if user.reset_code != data['kod']:
            raise serializers.ValidationError({"kod": "Kod noto'g'ri."})

        if not user.reset_code_expires or user.reset_code_expires < timezone.now():
            raise serializers.ValidationError({"kod": "Kod muddati tugagan."})

        data['user'] = user
        return data


class ChangePasswordSerializer(serializers.Serializer):
    eski_parol = serializers.CharField()
    yangi_parol = serializers.CharField(min_length=6)

    def validate_eski_parol(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Eski parol noto'g'ri.")
        return value
