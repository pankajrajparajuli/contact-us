from django.db import models

class ContactMessage(models.Model):
    email = models.EmailField()
    telephone = models.CharField(max_length=30)   # keep flexible; validate in serializer
    address = models.CharField(max_length=255)    # short address; use TextField if you expect longer
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
