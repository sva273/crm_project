from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from crm.models import Client, Deal, Task, Activity
from crm.serializers import ClientSerializer, DealSerializer, TaskSerializer, ActivitySerializer
from accounts.models import UserProfile


class IsAdminOrReadOnly(permissions.BasePermission):
    """Permission for read-only or admins"""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user.is_authenticated
        return (request.user.is_authenticated and 
                (request.user.is_staff or 
                 (hasattr(request.user, 'profile') and request.user.profile.is_admin())))


class IsManagerOrReadOnly(permissions.BasePermission):
    """Permission for managers and admins"""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user.is_authenticated
        if not request.user.is_authenticated:
            return False
        if request.user.is_staff:
            return True
        if hasattr(request.user, 'profile'):
            return request.user.profile.is_admin() or request.user.profile.is_manager()
        return False


class ClientViewSet(viewsets.ModelViewSet):
    """ViewSet for clients"""
    serializer_class = ClientSerializer
    permission_classes = [IsManagerOrReadOnly]
    
    def get_queryset(self):
        # Optimize: Use select_related to avoid N+1 queries
        queryset = Client.objects.select_related('manager').all()
        user = self.request.user
        
        # Filter by roles
        if hasattr(user, 'profile'):
            if user.profile.role == 'viewer' or user.profile.role == 'manager':
                queryset = queryset.filter(manager=user)
        
        # Filters
        status = self.request.query_params.get('status', None)
        if status:
            queryset = queryset.filter(status=status)
        
        manager = self.request.query_params.get('manager', None)
        if manager:
            queryset = queryset.filter(manager_id=manager)
        
        return queryset


class DealViewSet(viewsets.ModelViewSet):
    """ViewSet for deals"""
    serializer_class = DealSerializer
    permission_classes = [IsManagerOrReadOnly]
    
    def get_queryset(self):
        # Optimize: Use select_related to avoid N+1 queries
        queryset = Deal.objects.select_related('client', 'manager').all()
        user = self.request.user
        
        # Filter by roles
        if hasattr(user, 'profile'):
            if user.profile.role in ['viewer', 'manager']:
                queryset = queryset.filter(manager=user)
        
        # Filters
        stage = self.request.query_params.get('stage', None)
        if stage:
            queryset = queryset.filter(stage=stage)
        
        client = self.request.query_params.get('client', None)
        if client:
            queryset = queryset.filter(client_id=client)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def update_stage(self, request, pk=None):
        """Update deal stage"""
        deal = self.get_object()
        new_stage = request.data.get('stage')
        
        if new_stage in dict(Deal._meta.get_field('stage').choices):
            old_stage = deal.stage
            deal.stage = new_stage
            deal.save()
            
            # Record in history
            Activity.objects.create(
                user=request.user,
                deal=deal,
                activity_type='status_change',
                action=f'Stage changed from "{dict(Deal._meta.get_field("stage").choices)[old_stage]}" to "{deal.get_stage_display()}"'
            )
            
            return Response({'success': True, 'stage': deal.stage})
        
        return Response({'success': False, 'error': 'Invalid stage'}, status=400)


class TaskViewSet(viewsets.ModelViewSet):
    """ViewSet for tasks"""
    serializer_class = TaskSerializer
    permission_classes = [IsManagerOrReadOnly]
    
    def get_queryset(self):
        # Optimize: Use select_related to avoid N+1 queries
        queryset = Task.objects.select_related('assigned_to', 'client', 'deal').all()
        user = self.request.user
        
        # Filter by roles
        if hasattr(user, 'profile'):
            if user.profile.role in ['viewer', 'manager']:
                queryset = queryset.filter(assigned_to=user)
        
        # Filters
        completed = self.request.query_params.get('completed', None)
        if completed is not None:
            queryset = queryset.filter(completed=completed.lower() == 'true')
        
        assigned_to = self.request.query_params.get('assigned_to', None)
        if assigned_to:
            queryset = queryset.filter(assigned_to_id=assigned_to)
        
        return queryset


class ActivityViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for activity history (read-only)"""
    serializer_class = ActivitySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Optimize: Use select_related to avoid N+1 queries
        queryset = Activity.objects.select_related('user', 'client', 'deal').all()
        user = self.request.user
        
        # Filter by roles
        if hasattr(user, 'profile'):
            if user.profile.role in ['viewer', 'manager']:
                queryset = queryset.filter(user=user)
        
        # Filters
        client = self.request.query_params.get('client', None)
        if client:
            queryset = queryset.filter(client_id=client)
        
        deal = self.request.query_params.get('deal', None)
        if deal:
            queryset = queryset.filter(deal_id=deal)
        
        activity_type = self.request.query_params.get('activity_type', None)
        if activity_type:
            queryset = queryset.filter(activity_type=activity_type)
        
        return queryset

