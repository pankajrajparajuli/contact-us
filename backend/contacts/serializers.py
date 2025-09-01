from rest_framework import serializers
from .models import ContactMessage
import re

PHONE_RE = re.compile(r"^[\d\s+\-()]{7,20}$")  # simple, human-friendly

class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = ["id", "email", "telephone", "address", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_email(self, v):
        return v.strip().lower()

    def validate_telephone(self, v):
        v = v.strip()
        if not PHONE_RE.match(v):
            raise serializers.ValidationError("Enter a valid phone number.")
        return v

    def validate_address(self, v):
        v = v.strip()
        if len(v) < 5:
            raise serializers.ValidationError("Address is too short.")
        if len(v) > 255:
            raise serializers.ValidationError("Address is too long (max 255).")
        return v