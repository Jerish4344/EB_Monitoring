"""
Custom decorators for role-based access control
"""

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from functools import wraps


def role_required(*roles):
    """
    Decorator to restrict view access to specific roles
    
    Usage:
        @role_required('ADMIN', 'STORE_MANAGER')
        def my_view(request):
            ...
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped_view(request, *args, **kwargs):
            if not hasattr(request.user, 'profile'):
                raise PermissionDenied("User profile not found")
            
            if request.user.profile.role not in roles:
                raise PermissionDenied("You don't have permission to access this page")
            
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator


def admin_required(view_func):
    """Decorator to restrict view to admin only"""
    return role_required('ADMIN')(view_func)


def manager_or_admin_required(view_func):
    """Decorator to restrict view to managers and admins"""
    return role_required('ADMIN', 'STORE_MANAGER')(view_func)
