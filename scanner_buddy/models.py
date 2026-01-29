from django.db import models
from allianceauth.eveonline.models import EveCharacter


class ScannerBuddy(models.Model):
    """Meta model for app permissions"""

    class Meta:
        managed = False
        default_permissions = ()
        permissions = (
            ('basic_access', 'Can access this app'),
        )


class Bookmark(models.Model):
    id = models.CharField(primary_key=True, max_length=100)
    system = models.CharField(max_length=50)
    timestamp = models.DateTimeField()
    character = models.CharField(max_length=100)
    bookmark = models.CharField(max_length=200)  # Should this be TextField?


class HallOfFame(models.Model):
    main_character = models.OneToOneField(
        EveCharacter,
        primary_key=True,
        on_delete=models.CASCADE,
        max_length=100)
    days = models.IntegerField()
    probed = models.IntegerField()
