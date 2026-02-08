from django.db import models


class LoginUser(models.Model):
    id = models.BigAutoField(primary_key=True)
    user_id = models.CharField(max_length=255, unique=True)
    name = models.CharField(max_length=255, null=True, blank=True)
    email = models.EmailField(max_length=255, null=True, blank=True)
    phone = models.CharField(max_length=255, null=True, blank=True)
    role = models.BigIntegerField()
    password = models.CharField(max_length=255)
    image = models.CharField(max_length=255, null=True, blank=True)
    status = models.BooleanField(default=True)  # 1 = active, 0 = inactive
    email_verified_at = models.DateTimeField(null=True, blank=True)
    remember_token = models.CharField(max_length=100, null=True, blank=True)
    added_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'login__users'
        managed = False  # IMPORTANT: do NOT let Django touch this table

    def __str__(self):
        return self.email or self.user_id
