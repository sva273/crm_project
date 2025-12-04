from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import UserProfile
from django.contrib.auth.models import User


@login_required
def profile_view(request):
    """User profile"""
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    return render(request, 'accounts/profile.html', {'profile': profile})


@login_required
def users_list(request):
    """Users list (admin only)"""
    if not (request.user.is_staff or (hasattr(request.user, 'profile') and request.user.profile.is_admin())):
        messages.error(request, 'You do not have permission to view this page.')
        return redirect('dashboard')
    
    users = User.objects.all()
    return render(request, 'accounts/users_list.html', {'users': users})

