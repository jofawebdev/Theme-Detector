from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from PIL import Image

class ScanResult(models.Model):
    """
    Model to store scan results
    """
    url = models.URLField(max_length=500)
    cms = models.CharField(max_length=100, blank=True, null=True)
    theme = models.CharField(max_length=200, blank=True, null=True)
    plugins = models.JSONField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    # Add user relationship
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='scans'
    )

    def __str__(self):
        return f"Scan of {self.url} at {self.timestamp}"
    

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    image = models.ImageField(default='default.jpg', upload_to='profile_pics', help_text="Upload a profile picture (300x300 recommended)")

    def __str__(self):
        return f'{self.user.username} Profile'
    

    def save(self, *args, **kwargs):
        # Call the original save() method with all parameters.
        super().save(*args, **kwargs)

        img = Image.open(self.image.path)

        if img.height > 300 or img.width > 300:
            output_size = (300, 300)
            img.thumbnail(output_size)
            img.save(self.image.path)