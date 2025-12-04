from rest_framework import serializers
from .models import Client, Deal, Task, Activity
from django.contrib.auth.models import User


def foreign_key_field(model, source, required=True, allow_null=False):
    """Helper to create PrimaryKeyRelatedField for foreign keys"""
    return serializers.PrimaryKeyRelatedField(
        queryset=model.objects.all(),
        source=source,
        write_only=True,
        required=required,
        allow_null=allow_null
    )


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class ClientSerializer(serializers.ModelSerializer):
    manager = UserSerializer(read_only=True)
    manager_id = foreign_key_field(User, 'manager', required=False, allow_null=True)
    
    class Meta:
        model = Client
        fields = ['id', 'name', 'company', 'email', 'phone', 'source', 'status', 
                  'manager', 'manager_id', 'created_at']
        read_only_fields = ['created_at']


class ClientListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for nested use"""
    manager = UserSerializer(read_only=True)
    
    class Meta:
        model = Client
        fields = ['id', 'name', 'company', 'email', 'manager']


class DealSerializer(serializers.ModelSerializer):
    client = ClientListSerializer(read_only=True)
    client_id = foreign_key_field(Client, 'client')
    manager = UserSerializer(read_only=True)
    manager_id = foreign_key_field(User, 'manager', required=False, allow_null=True)
    
    class Meta:
        model = Deal
        fields = ['id', 'title', 'client', 'client_id', 'amount', 'stage', 
                  'close_date', 'manager', 'manager_id', 'created_at']
        read_only_fields = ['created_at']


class DealListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for nested use"""
    client = ClientListSerializer(read_only=True)
    manager = UserSerializer(read_only=True)
    
    class Meta:
        model = Deal
        fields = ['id', 'title', 'client', 'amount', 'stage', 'manager']


class TaskSerializer(serializers.ModelSerializer):
    assigned_to = UserSerializer(read_only=True)
    assigned_to_id = foreign_key_field(User, 'assigned_to')
    client = ClientListSerializer(read_only=True)
    client_id = foreign_key_field(Client, 'client', required=False, allow_null=True)
    deal = DealListSerializer(read_only=True)
    deal_id = foreign_key_field(Deal, 'deal', required=False, allow_null=True)
    
    class Meta:
        model = Task
        fields = ['id', 'title', 'due_date', 'completed', 'comments', 
                  'assigned_to', 'assigned_to_id', 'client', 'client_id', 
                  'deal', 'deal_id', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class ActivitySerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    client = ClientListSerializer(read_only=True)
    deal = DealListSerializer(read_only=True)
    
    class Meta:
        model = Activity
        fields = ['id', 'user', 'activity_type', 'action', 'notes', 
                  'client', 'deal', 'timestamp']
        read_only_fields = ['timestamp']

