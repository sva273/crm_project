from accounts.models import UserProfile
from .models import Activity


def get_user_profile(user):
    """Get or create user profile"""
    profile, created = UserProfile.objects.get_or_create(user=user)
    return profile


def get_filtered_queryset(user, model_class, manager_field='manager', assigned_field='assigned_to'):
    """Get filtered queryset based on user role"""
    profile = get_user_profile(user)
    
    if profile.role == 'admin':
        return model_class.objects.all()
    elif profile.role in ['viewer', 'manager']:
        if model_class.__name__ == 'Task':
            return model_class.objects.filter(**{assigned_field: user})
        return model_class.objects.filter(**{manager_field: user})
    return model_class.objects.none()


def create_activity(user, activity_type, action, client=None, deal=None, notes=''):
    """Create activity record"""
    return Activity.objects.create(
        user=user,
        client=client,
        deal=deal,
        activity_type=activity_type,
        action=action,
        notes=notes
    )


def get_object_activities(obj, limit=20):
    """Get activities for client or deal"""
    if hasattr(obj, 'activities'):
        return obj.activities.select_related('user').all()[:limit]
    return []

