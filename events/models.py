from django.db import models

# Create your models here.
class Events(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255)
    all = models.IntegerField()
    status = models.IntegerField()
    added_at = models.DateTimeField()
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'events'