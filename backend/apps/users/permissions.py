from rest_framework.permissions import BasePermission
from rest_framework.exceptions import PermissionDenied


class IsQariya(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.rol == 'qariya'


class IsVoluntyor(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.rol == 'voluntyor'


class IsAdmin(BasePermission):
    message = "Bu bo'lim faqat adminlar uchun."

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.rol == 'admin'


class IsQariyaOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.rol in ['qariya', 'admin']


class IsVoluntoyorOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.rol in ['voluntyor', 'admin']


class IsOwnerOrAdmin(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.rol == 'admin':
            return True
        if hasattr(obj, 'qariya'):
            return obj.qariya == request.user
        return obj == request.user
