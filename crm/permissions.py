from django.core.exceptions import PermissionDenied


def get_user_role(user):
    """Get user role from profile or fallback to staff check"""
    if not user.is_authenticated:
        return None
    if hasattr(user, 'profile'):
        return user.profile.role
    if user.is_staff:
        return 'admin'
    return None


def is_admin(user):
    """Check if user is administrator"""
    return get_user_role(user) == 'admin'


def is_manager(user):
    """Check if user is manager or administrator"""
    role = get_user_role(user)
    return role in ['admin', 'manager']


def check_role(user, *allowed_roles):
    """Check if user has one of the allowed roles"""
    if not user.is_authenticated:
        return False
    user_role = get_user_role(user)
    return user_role in allowed_roles if user_role else False


# DRF Permissions
try:
    from rest_framework import permissions as drf_permissions
    
    class IsAdminOrReadOnly(drf_permissions.BasePermission):
        """Administrators have full access, others read-only"""
        def has_permission(self, request, view):
            if request.method in drf_permissions.SAFE_METHODS:
                return request.user.is_authenticated
            return is_admin(request.user)
    
    class IsManagerOrReadOnly(drf_permissions.BasePermission):
        """Managers and administrators have full access, others read-only"""
        def has_permission(self, request, view):
            if request.method in drf_permissions.SAFE_METHODS:
                return request.user.is_authenticated
            return is_manager(request.user)
    
    class IsAdmin(drf_permissions.BasePermission):
        """Only administrators"""
        def has_permission(self, request, view):
            return is_admin(request.user)
    
    class IsManager(drf_permissions.BasePermission):
        """Managers and administrators"""
        def has_permission(self, request, view):
            return is_manager(request.user)
    
    class IsOwnerOrReadOnly(drf_permissions.BasePermission):
        """Object owner (manager) or administrator"""
        def has_object_permission(self, request, view, obj):
            if request.method in drf_permissions.SAFE_METHODS:
                return request.user.is_authenticated
            if is_admin(request.user):
                return True
            if hasattr(obj, 'manager'):
                return obj.manager == request.user
            if hasattr(obj, 'assigned_to'):
                return obj.assigned_to == request.user
            return False

except ImportError:
    pass


def require_role(*allowed_roles):
    """
    Decorator to check user role in function-based views
    Usage: @require_role('admin', 'manager')
    """
    from functools import wraps
    from django.contrib import messages
    from django.shortcuts import redirect
    
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            
            if not check_role(request.user, *allowed_roles):
                messages.error(request, 'You do not have permission to access this page.')
                from django.core.exceptions import PermissionDenied
                raise PermissionDenied
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def can_view_object(user, obj):
    """Check if user can view object"""
    if not user.is_authenticated:
        return False
    if is_admin(user):
        return True
    if hasattr(obj, 'manager'):
        return obj.manager == user
    if hasattr(obj, 'assigned_to'):
        return obj.assigned_to == user
    return False


def can_edit_object(user, obj):
    """Check if user can edit object"""
    if not user.is_authenticated:
        return False
    if is_admin(user):
        return True
    if get_user_role(user) == 'manager':
        if hasattr(obj, 'manager'):
            return obj.manager == user
        if hasattr(obj, 'assigned_to'):
            return obj.assigned_to == user
    return False
