from django.contrib import admin
from .models import Client, Deal, Task, Activity


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['name', 'company', 'email', 'phone', 'source', 'status', 'manager', 'created_at']
    list_filter = ['status', 'source', 'manager', 'created_at']
    search_fields = ['name', 'company', 'email', 'phone']
    list_editable = ['status']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    list_select_related = ['manager']


@admin.register(Deal)
class DealAdmin(admin.ModelAdmin):
    list_display = ['title', 'client', 'amount', 'stage', 'close_date', 'manager', 'created_at']
    list_filter = ['stage', 'manager', 'created_at', 'close_date']
    search_fields = ['title', 'client__name', 'client__company']
    list_editable = ['stage']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    raw_id_fields = ['client', 'manager']
    list_select_related = ['client', 'manager']


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'assigned_to', 'client', 'deal', 'due_date', 'completed', 'created_at']
    list_filter = ['completed', 'assigned_to', 'due_date', 'created_at']
    search_fields = ['title', 'comments', 'client__name', 'deal__title']
    list_editable = ['completed']
    date_hierarchy = 'due_date'
    ordering = ['due_date']
    raw_id_fields = ['assigned_to', 'client', 'deal']
    list_select_related = ['assigned_to', 'client', 'deal']


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'user', 'activity_type', 'action', 'client', 'deal']
    list_filter = ['activity_type', 'timestamp', 'user']
    search_fields = ['action', 'notes', 'client__name', 'deal__title']
    date_hierarchy = 'timestamp'
    ordering = ['-timestamp']
    raw_id_fields = ['user', 'client', 'deal']
    readonly_fields = ['timestamp']
    list_select_related = ['user', 'client', 'deal']


