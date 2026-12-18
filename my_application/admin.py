
from django.contrib import admin
from .models import my_application


@admin.register(my_application)
class LeadAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'email',
        'phone',
        'company',
        'status',
        'priority',
        'created_at',
    )

    list_filter = ('status', 'priority', 'source')

    search_fields = ('name', 'email', 'phone', 'company')

    ordering = ('-created_at',)
