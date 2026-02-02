from django.db import models
from django.contrib.auth.models import User
# Create your models here.

class UserProfile(models.Model):
    USER_ROLES = [
        ('Superadmin', 'Superadmin'),
        ('Subadmin', 'Subadmin'),
        ('Admin', 'Admin'),
        ('Miniadmin', 'Miniadmin'),
        ('Master', 'Master'),
        ('Super', 'Super'),
        ('Agent', 'Agent'),
        ('Client', 'Client'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name  = models.CharField(max_length=100)
    coins = models.IntegerField(default=0)
    refrence = models.CharField(max_length=100, unique=False)

    share = models.FloatField(default=0)
    commissionType = models.CharField(max_length=100, blank=False, null=False)
    matchCommission = models.FloatField(default=0)
    sessionCommission = models.FloatField(default=0)

    casinoShare = models.FloatField(default=0)
   
    created_by = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='downline'
    )
    mapped_under = models.ForeignKey(
        'self',
        on_delete=models.PROTECT,   # prevents breaking hierarchy
        null=True,
        blank=True,
        related_name='direct_downlines'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    role = models.CharField(max_length=20, choices=USER_ROLES)

    ip_address = models.GenericIPAddressField(null=True, blank=True)
    location = models.CharField(max_length=30, blank=True, null=True)
   

    def __str__(self):
        return self.user.username
