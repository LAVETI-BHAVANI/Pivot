from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('ENGINEER', 'Engineer'),
        ('INVESTOR', 'Investor'),
        ('ADMIN', 'Platform Admin'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='ENGINEER')
    phone = models.CharField(max_length=15, blank=True, null=True)

class Profile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    
    # Engineer/Investor fields
    organization_info = models.TextField(blank=True, null=True, verbose_name="College Details")
    certifications = models.TextField(blank=True, null=True)
    cert_image1 = models.ImageField(upload_to='certifications/', blank=True, null=True, verbose_name="Certification Photo 1")
    cert1_verified = models.BooleanField(default=False, verbose_name="Cert 1 Verified")
    cert_image2 = models.ImageField(upload_to='certifications/', blank=True, null=True, verbose_name="Certification Photo 2")
    cert2_verified = models.BooleanField(default=False, verbose_name="Cert 2 Verified")
    cert_image3 = models.ImageField(upload_to='certifications/', blank=True, null=True, verbose_name="Certification Photo 3")
    cert3_verified = models.BooleanField(default=False, verbose_name="Cert 3 Verified")
    
    # Engineer specific fields
    graduation = models.CharField(max_length=100, blank=True, null=True, verbose_name="Graduation/Degree")
    skills = models.CharField(max_length=255, blank=True, null=True, verbose_name="Primary Skills")
    
    # Investor specific fields
    company = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"
