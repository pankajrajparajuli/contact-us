# contacts/views.py
from rest_framework import viewsets, permissions
from rest_framework.throttling import AnonRateThrottle
from .models import ContactMessage
from .serializers import ContactMessageSerializer

class CreateOnlyOrAdminPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        if view.action == "create":
            return True
        return bool(request.user and request.user.is_staff)

class ContactMessageViewSet(viewsets.ModelViewSet):
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer
    permission_classes = [CreateOnlyOrAdminPermission]

    def get_throttles(self):
        return [AnonRateThrottle()] if self.action == "create" else []
