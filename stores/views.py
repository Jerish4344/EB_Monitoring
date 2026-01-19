"""
Views for EB Monitoring System

This module contains all views for:
- Dashboard and KPI display
- Store CRUD operations
- EB Reading entry and management
- Role-based access control
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.db.models import Q
from django.core.exceptions import PermissionDenied
from django.utils.decorators import method_decorator
from datetime import datetime
from decimal import Decimal

from .models import Store, EBReading, TariffRate, UserProfile
from .forms import StoreForm, EBReadingForm, DashboardFilterForm
from .services import CalculationService
from .decorators import admin_required, manager_or_admin_required


# Authentication Views
def user_login(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if hasattr(user, 'profile'):
                login(request, user)
                messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
                return redirect('dashboard')
            else:
                messages.error(request, 'Your account does not have a profile. Please contact admin.')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'stores/login.html')


@login_required
def user_logout(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')


@login_required
def dashboard(request):
    """
    Main dashboard view with KPIs and visualizations
    Role-based filtering applied
    """
    user_profile = request.user.profile
    
    # Technicians should not access dashboard, redirect to readings
    if user_profile.is_technician():
        messages.info(request, 'Technicians can only access EB Readings.')
        return redirect('reading_list')
    
    # Get filter parameters
    year = request.GET.get('year')
    month = request.GET.get('month')
    store_id = request.GET.get('store')
    eb_type = request.GET.get('eb_type')
    
    # Set defaults to current month/year if not provided
    now = datetime.now()
    year = int(year) if year else now.year
    month = int(month) if month else now.month
    
    # Get accessible stores based on role
    accessible_stores = user_profile.get_accessible_stores()
    
    # If user selects a store they don't have access to, ignore it
    if store_id:
        try:
            store_id = int(store_id)
            if not accessible_stores.filter(id=store_id).exists():
                messages.warning(request, 'You do not have access to the selected store.')
                store_id = None
        except (ValueError, TypeError):
            store_id = None
    
    # Get monthly data with filters (restricted to accessible stores)
    monthly_data = CalculationService.get_monthly_data(
        store_id=store_id,
        year=year,
        month=month,
        eb_type=eb_type,
        accessible_stores=accessible_stores
    )
    
    # Get store-wise data (restricted to accessible stores)
    store_wise_data = CalculationService.get_store_wise_data(
        year, 
        month,
        accessible_stores=accessible_stores
    )
    
    # Get monthly trend data
    trend_data = CalculationService.get_monthly_trend(
        store_id=store_id, 
        months=6,
        accessible_stores=accessible_stores
    )
    
    # Prepare chart data for unit distribution
    chart_data = {
        'labels': ['Normal', 'Peak', 'Non-Peak'],
        'data': [
            float(monthly_data['total_normal_units']),
            float(monthly_data['total_peak_units']),
            float(monthly_data['total_non_peak_units']),
        ]
    }
    
    # Create filter form with accessible stores only
    filter_form = DashboardFilterForm(initial={
        'year': year,
        'month': month,
        'store': store_id,
        'eb_type': eb_type,
    })
    
    context = {
        'monthly_data': monthly_data,
        'store_wise_data': store_wise_data,
        'chart_data': chart_data,
        'trend_data': trend_data,
        'stores': accessible_stores.order_by('store_name'),
        'filter_form': filter_form,
        'selected_year': year,
        'selected_month': month,
        'selected_store': store_id,
        'selected_eb_type': eb_type,
        'user_profile': user_profile,
    }
    
    return render(request, 'stores/dashboard.html', context)


# Store Views
class StoreListView(LoginRequiredMixin, ListView):
    """List all stores (filtered by role)"""
    model = Store
    template_name = 'stores/store_list.html'
    context_object_name = 'stores'
    paginate_by = 10
    
    def dispatch(self, request, *args, **kwargs):
        """Technicians should not access stores list"""
        if request.user.profile.is_technician():
            messages.info(request, 'Technicians can only access EB Readings.')
            return redirect('reading_list')
        return super().dispatch(request, *args, **kwargs)
    
    def get_queryset(self):
        user_profile = self.request.user.profile
        queryset = user_profile.get_accessible_stores()
        
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(store_name__icontains=search) |
                Q(location__icontains=search)
            )
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user_profile'] = self.request.user.profile
        return context


@method_decorator(admin_required, name='dispatch')
class StoreCreateView(LoginRequiredMixin, CreateView):
    """Create a new store (Admin only)"""
    model = Store
    form_class = StoreForm
    template_name = 'stores/store_form.html'
    success_url = reverse_lazy('store_list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Store created successfully!')
        return super().form_valid(form)


@method_decorator(admin_required, name='dispatch')
class StoreUpdateView(LoginRequiredMixin, UpdateView):
    """Update an existing store (Admin only)"""
    model = Store
    form_class = StoreForm
    template_name = 'stores/store_form.html'
    success_url = reverse_lazy('store_list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Store updated successfully!')
        return super().form_valid(form)


@method_decorator(admin_required, name='dispatch')
class StoreDeleteView(LoginRequiredMixin, DeleteView):
    """Delete a store (Admin only)"""
    model = Store
    template_name = 'stores/store_confirm_delete.html'
    success_url = reverse_lazy('store_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Store deleted successfully!')
        return super().delete(request, *args, **kwargs)


# EB Reading Views
class EBReadingListView(LoginRequiredMixin, ListView):
    """List all EB readings (filtered by role)"""
    model = EBReading
    template_name = 'stores/reading_list.html'
    context_object_name = 'readings'
    paginate_by = 20
    
    def get_queryset(self):
        user_profile = self.request.user.profile
        accessible_stores = user_profile.get_accessible_stores()
        
        queryset = EBReading.objects.select_related('store').filter(
            store__in=accessible_stores
        )
        
        # Filter by store
        store_id = self.request.GET.get('store')
        if store_id:
            queryset = queryset.filter(store_id=store_id)
        
        # Filter by date range
        from_date = self.request.GET.get('from_date')
        to_date = self.request.GET.get('to_date')
        if from_date:
            queryset = queryset.filter(reading_date__gte=from_date)
        if to_date:
            queryset = queryset.filter(reading_date__lte=to_date)
        
        return queryset.order_by('-reading_date')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_profile = self.request.user.profile
        context['stores'] = user_profile.get_accessible_stores().order_by('store_name')
        context['user_profile'] = user_profile
        return context


class EBReadingCreateView(LoginRequiredMixin, CreateView):
    """Create a new EB reading (all roles for assigned stores)"""
    model = EBReading
    form_class = EBReadingForm
    template_name = 'stores/reading_form.html'
    success_url = reverse_lazy('reading_list')
    
    def get_form(self, form_class=None):
        """Limit store choices to accessible stores"""
        form = super().get_form(form_class)
        user_profile = self.request.user.profile
        form.fields['store'].queryset = user_profile.get_accessible_stores()
        return form
    
    def form_valid(self, form):
        # Check if user has access to the selected store
        user_profile = self.request.user.profile
        store = form.cleaned_data['store']
        
        if not user_profile.can_access_store(store):
            messages.error(self.request, 'You do not have access to this store.')
            return self.form_invalid(form)
        
        try:
            messages.success(self.request, 'EB reading created successfully!')
            return super().form_valid(form)
        except Exception as e:
            messages.error(self.request, f'Error creating reading: {str(e)}')
            return self.form_invalid(form)


class EBReadingUpdateView(LoginRequiredMixin, UpdateView):
    """Update an existing EB reading (Admin and Store Manager only)"""
    model = EBReading
    form_class = EBReadingForm
    template_name = 'stores/reading_form.html'
    success_url = reverse_lazy('reading_list')
    
    def dispatch(self, request, *args, **kwargs):
        """Check if user can manage readings"""
        if not request.user.profile.can_manage_readings():
            raise PermissionDenied("Only Admin and Store Managers can edit readings.")
        return super().dispatch(request, *args, **kwargs)
    
    def get_object(self, queryset=None):
        """Ensure user has access to the store"""
        obj = super().get_object(queryset)
        user_profile = self.request.user.profile
        
        if not user_profile.can_access_store(obj.store):
            raise PermissionDenied("You do not have access to this store.")
        
        return obj
    
    def get_form(self, form_class=None):
        """Limit store choices to accessible stores"""
        form = super().get_form(form_class)
        user_profile = self.request.user.profile
        form.fields['store'].queryset = user_profile.get_accessible_stores()
        return form
    
    def form_valid(self, form):
        try:
            messages.success(self.request, 'EB reading updated successfully!')
            return super().form_valid(form)
        except Exception as e:
            messages.error(self.request, f'Error updating reading: {str(e)}')
            return self.form_invalid(form)


class EBReadingDeleteView(LoginRequiredMixin, DeleteView):
    """Delete an EB reading (Admin and Store Manager only)"""
    model = EBReading
    template_name = 'stores/reading_confirm_delete.html'
    success_url = reverse_lazy('reading_list')
    
    def dispatch(self, request, *args, **kwargs):
        """Check if user can manage readings"""
        if not request.user.profile.can_manage_readings():
            raise PermissionDenied("Only Admin and Store Managers can delete readings.")
        return super().dispatch(request, *args, **kwargs)
    
    def get_object(self, queryset=None):
        """Ensure user has access to the store"""
        obj = super().get_object(queryset)
        user_profile = self.request.user.profile
        
        if not user_profile.can_access_store(obj.store):
            raise PermissionDenied("You do not have access to this store.")
        
        return obj
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'EB reading deleted successfully!')
        return super().delete(request, *args, **kwargs)


# Tariff Rate Views
@login_required
def tariff_rate_list(request):
    """List all tariff rates (Admin and Store Manager only)"""
    user_profile = request.user.profile
    
    # Technicians should not access tariff rates
    if user_profile.is_technician():
        messages.info(request, 'Technicians can only access EB Readings.')
        return redirect('reading_list')
    
    rates = TariffRate.objects.all().order_by('-effective_from', 'unit_type')
    return render(request, 'stores/tariff_list.html', {'rates': rates})
