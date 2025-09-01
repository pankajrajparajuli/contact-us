from django.conf import settings
from django.core.mail import send_mail
from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle

from .models import ContactMessage
from .serializers import ContactMessageSerializer


class CreateOnlyOrAdminPermission(permissions.BasePermission):
    """
    Allow anyone to create; all other actions require admin.
    """
    def has_permission(self, request, view):
        if view.action in ["create"]:
            return True
        return bool(request.user and request.user.is_staff)


class ContactMessageViewSet(viewsets.ModelViewSet):
    """
    Public: POST /api/contact-messages/  -> create a message
    Admin:  GET /api/contact-messages/   -> list messages
            GET /api/contact-messages/{id}/ -> retrieve a message
    """
    queryset = ContactMessage.objects.all().order_by("-created_at")
    serializer_class = ContactMessageSerializer
    permission_classes = [CreateOnlyOrAdminPermission]

    # Throttle only create action for anonymous users
    def get_throttles(self):
        if self.action == "create":
            return [AnonRateThrottle()]
        return []

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        instance = serializer.save()  # status defaults to "new" if you set it in your model

        # Send notification email if configured
        notify_to = getattr(settings, "CONTACT_NOTIFY_EMAIL", None)
        default_from = getattr(settings, "DEFAULT_FROM_EMAIL", None)

        if notify_to and default_from:
            subject = f"[Contact] {instance.subject} — {instance.name}"
            body = (
                f"New contact message:\n\n"
                f"Name: {instance.name}\n"
                f"Email: {instance.email}\n"
                f"Subject: {instance.subject}\n\n"
                f"Message:\n{instance.message}\n\n"
                f"Received at: {instance.created_at:%Y-%m-%d %H:%M}"
            )
            # Errors should not break API response; fail silently in dev
            try:
                send_mail(subject, body, default_from, [notify_to], fail_silently=True)
            except Exception:
                pass

        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

