from django.db import models

# Create your models here.
class Student(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    age = models.PositiveIntegerField(default=16)
    photo = models.ImageField(upload_to='image')
    email = models.CharField(max_length=100, unique=True)
    branch = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=100, blank=True)

    total_fees = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    fees_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def fees_remaining(self):
        return self.total_fees - self.fees_paid

    def save(self, *args, **kwargs):
        # IF you want to calculate fees_remaining automatically, you can do it here before saving
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"