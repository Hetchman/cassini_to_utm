from django.db import models
from django.contrib.auth.models import User


class ConversionHistory(models.Model):
    """
    Model to store conversion history for users.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    conversion_type = models.CharField(max_length=50, choices=[
        ('cassini_to_utm', 'Cassini to UTM'),
        ('utm_to_cassini', 'UTM to Cassini'),
    ])
    input_x = models.FloatField()
    input_y = models.FloatField()
    output_x = models.FloatField()
    output_y = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Conversion History'
        verbose_name_plural = 'Conversion Histories'
    
    def __str__(self):
        return f"{self.conversion_type} - {self.created_at}"


class TransformationParameters(models.Model):
    """
    Model to store different transformation parameter sets.
    """
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    a_parameter = models.FloatField(help_text="Scale and rotation parameter (a)")
    b_parameter = models.FloatField(help_text="Rotation parameter (b)")
    tx_parameter = models.FloatField(help_text="Translation parameter X (Tx)")
    ty_parameter = models.FloatField(help_text="Translation parameter Y (Ty)")
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-is_default', 'name']
        verbose_name = 'Transformation Parameters'
        verbose_name_plural = 'Transformation Parameters'
    
    def __str__(self):
        return self.name
