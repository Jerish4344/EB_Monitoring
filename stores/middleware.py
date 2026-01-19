"""
Middleware for role-based access control
"""

from django.shortcuts import redirect
from django.urls import reverse


class RoleBasedAccessMiddleware:
    """
    Middleware to ensure users have profiles and redirect to appropriate pages
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Allow access to login, logout, and admin pages
        if request.path.startswith('/admin/') or \
           request.path.startswith('/login/') or \
           request.path.startswith('/logout/') or \
           request.path.startswith('/static/'):
            return self.get_response(request)
        
        # If user is authenticated but doesn't have a profile, redirect to admin
        if request.user.is_authenticated and not hasattr(request.user, 'profile'):
            if request.user.is_superuser:
                # Allow superuser without profile to access admin
                if not request.path.startswith('/admin/'):
                    return redirect('/admin/')
        
        response = self.get_response(request)
        return response
