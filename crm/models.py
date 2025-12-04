from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .choices import (
    CLIENT_SOURCE_CHOICES,
    CLIENT_STATUS_CHOICES,
    DEAL_STAGE_CHOICES,
    ACTIVITY_TYPE_CHOICES,
)

# Create your models here.

class Client(models.Model):
    name = models.CharField(max_length=255, verbose_name="Name")
    company = models.CharField(max_length=255, blank=True, verbose_name="Company")
    email = models.EmailField(blank=True, verbose_name="Email")
    phone = models.CharField(max_length=50, blank=True, verbose_name="Phone")
    source = models.CharField(max_length=100, choices=CLIENT_SOURCE_CHOICES, verbose_name="Source")
    status = models.CharField(max_length=50, choices=CLIENT_STATUS_CHOICES, default='new', verbose_name="Status", db_index=True)
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='clients', verbose_name="Manager", db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created", db_index=True)

    class Meta:
        verbose_name = "Client"
        verbose_name_plural = "Clients"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'manager']),
            models.Index(fields=['source', 'status']),
        ]

    def __str__(self):
        return self.name


class Deal(models.Model):
    title = models.CharField(max_length=255, verbose_name="Title")
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='deals', verbose_name="Client", db_index=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Amount")
    stage = models.CharField(max_length=50, choices=DEAL_STAGE_CHOICES, default='contact', verbose_name="Stage", db_index=True)
    close_date = models.DateField(null=True, blank=True, verbose_name="Close Date", db_index=True)
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='deals', verbose_name="Manager", db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created", db_index=True)

    class Meta:
        verbose_name = "Deal"
        verbose_name_plural = "Deals"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['stage', 'manager']),
            models.Index(fields=['close_date', 'stage']),
        ]

    def __str__(self):
        return self.title


class Task(models.Model):
    title = models.CharField(max_length=255, verbose_name="Title")
    due_date = models.DateField(verbose_name="Due Date", db_index=True)
    completed = models.BooleanField(default=False, verbose_name="Completed", db_index=True)
    comments = models.TextField(blank=True, help_text="Task comments", verbose_name="Comments")

    assigned_to = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='tasks', verbose_name="Assigned To", db_index=True
    )

    client = models.ForeignKey(
        Client, on_delete=models.CASCADE, null=True, blank=True, related_name='tasks', verbose_name="Client", db_index=True
    )

    deal = models.ForeignKey(
        Deal, on_delete=models.CASCADE, null=True, blank=True, related_name='tasks', verbose_name="Deal", db_index=True
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Updated")

    class Meta:
        verbose_name = "Task"
        verbose_name_plural = "Tasks"
        ordering = ['due_date']
        indexes = [
            models.Index(fields=['assigned_to', 'completed', 'due_date']),
            models.Index(fields=['client', 'completed']),
            models.Index(fields=['deal', 'completed']),
        ]

    def clean(self):
        if not self.client and not self.deal:
            raise ValidationError("Task must be linked to a client or deal")

    def __str__(self):
        return self.title


class Activity(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='activities', db_index=True)
    activity_type = models.CharField(max_length=50, choices=ACTIVITY_TYPE_CHOICES, default='other', db_index=True)
    
    client = models.ForeignKey(
        Client, on_delete=models.CASCADE, null=True, blank=True, related_name='activities', db_index=True
    )

    deal = models.ForeignKey(
        Deal, on_delete=models.CASCADE, null=True, blank=True, related_name='activities', db_index=True
    )

    action = models.CharField(max_length=255, help_text="Action description")
    notes = models.TextField(blank=True, help_text="Additional notes")
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = "Activity"
        verbose_name_plural = "Activity History"
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['client', 'timestamp']),
            models.Index(fields=['deal', 'timestamp']),
            models.Index(fields=['user', 'timestamp']),
        ]

    def __str__(self):
        return f"{self.timestamp.strftime('%Y-%m-%d %H:%M')} — {self.get_activity_type_display()}: {self.action}"
