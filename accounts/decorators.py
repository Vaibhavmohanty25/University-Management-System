"""
Role-based access control decorators for the UMS application.
"""
from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps


def teacher_required(view_func):
    """Decorator to ensure only teachers can access the view"""
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, "Please login first.")
            return redirect('login')
        
        # Check if user has teacher role
        if hasattr(request.user, 'role') and request.user.role == 'TEACHER':
            return view_func(request, *args, **kwargs)
        
        messages.error(request, "You don't have permission to access this page. Only teachers are allowed.")
        return redirect('dashboard')
    
    return wrapped_view


def student_required(view_func):
    """Decorator to ensure only students can access the view"""
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, "Please login first.")
            return redirect('login')
        
        # Check if user has student role
        if hasattr(request.user, 'role') and request.user.role == 'STUDENT':
            return view_func(request, *args, **kwargs)
        
        messages.error(request, "You don't have permission to access this page. Only students are allowed.")
        return redirect('dashboard')
    
    return wrapped_view


def admin_required(view_func):
    """Decorator to ensure only admins can access the view"""
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, "Please login first.")
            return redirect('login')
        
        # Check if user is superuser or has admin role
        if request.user.is_superuser or (hasattr(request.user, 'role') and request.user.role == 'ADMIN'):
            return view_func(request, *args, **kwargs)
        
        messages.error(request, "You don't have permission to access this page. Only admins are allowed.")
        return redirect('dashboard')
    
    return wrapped_view
