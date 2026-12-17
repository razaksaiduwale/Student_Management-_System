from django.contrib import admin
from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'email', 'branch', 'phone_number', 'total_fees', 'fees_paid')
    search_fields = ('first_name', 'last_name', 'email')
    list_filter = ('branch',)
    ordering = ('-created_at',)