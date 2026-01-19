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


def dashboard(request):
    """
    Main dashboard view with KPIs and visualizations
    """
    # Get filter parameters
    year = request.GET.get('year')
    month = request.GET.get('month')
    store_id = request.GET.get('store')
    eb_type = request.GET.get('eb_type')
    
    # Set defaults to current month/year if not provided
    now = datetime.now()
    year = int(year) if year else now.year
    month = int(month) if month else now.month
    
    # Get monthly data with filters
    monthly_data = CalculationService.get_monthly_data(
        store_id=store_id,
        year=year,
        month=month,
        eb_type=eb_type
    )
    
    # Get store-wise data
    store_wise_data = CalculationService.get_store_wise_data(year, month)
    
    # Get monthly trend data
    trend_data = CalculationService.get_monthly_trend(store_id=store_id, months=6)
    
    # Prepare chart data for unit distribution
    chart_data = {
        'labels': ['Normal', 'Peak', 'Non-Peak'],
        'data': [
            float(monthly_data['total_normal_units']),
            float(monthly_data['total_peak_units']),
            float(monthly_data['total_non_peak_units']),
        ]
    }
    
    # Get all stores for filter dropdown
    stores = Store.objects.filter(is_active=True).order_by('store_name')
    
    # Create filter form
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
        'stores': stores,
        'filter_form': filter_form,
        'selected_year': year,
        'selected_month': month,
        'selected_store': store_id,
        'selected_eb_type': eb_type,
    }
    
    return render(request, 'stores/dashboard.html', context)


# Store Views
class StoreListView(ListView):
    """List all stores"""
    model = Store
    template_name = 'stores/store_list.html'
    context_object_name = 'stores'
    paginate_by = 10
    
    def get_queryset(self):
        queryset = Store.objects.all()
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(store_name__icontains=search) |
                Q(location__icontains=search)
            )
        return queryset


class StoreCreateView(CreateView):
    """Create a new store"""
    model = Store
    form_class = StoreForm
    template_name = 'stores/store_form.html'
    success_url = reverse_lazy('store_list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Store created successfully!')
        return super().form_valid(form)


class StoreUpdateView(UpdateView):
    """Update an existing store"""
    model = Store
    form_class = StoreForm
    template_name = 'stores/store_form.html'
    success_url = reverse_lazy('store_list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Store updated successfully!')
        return super().form_valid(form)


class StoreDeleteView(DeleteView):
    """Delete a store"""
    model = Store
    template_name = 'stores/store_confirm_delete.html'
    success_url = reverse_lazy('store_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Store deleted successfully!')
        return super().delete(request, *args, **kwargs)


# EB Reading Views
class EBReadingListView(ListView):
    """List all EB readings"""
    model = EBReading
    template_name = 'stores/reading_list.html'
    context_object_name = 'readings'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = EBReading.objects.select_related('store').all()
        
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
        context['stores'] = Store.objects.filter(is_active=True).order_by('store_name')
        return context


class EBReadingCreateView(CreateView):
    """Create a new EB reading"""
    model = EBReading
    form_class = EBReadingForm
    template_name = 'stores/reading_form.html'
    success_url = reverse_lazy('reading_list')
    
    def form_valid(self, form):
        try:
            messages.success(self.request, 'EB reading created successfully!')
            return super().form_valid(form)
        except Exception as e:
            messages.error(self.request, f'Error creating reading: {str(e)}')
            return self.form_invalid(form)


class EBReadingUpdateView(UpdateView):
    """Update an existing EB reading"""
    model = EBReading
    form_class = EBReadingForm
    template_name = 'stores/reading_form.html'
    success_url = reverse_lazy('reading_list')
    
    def form_valid(self, form):
        try:
            messages.success(self.request, 'EB reading updated successfully!')
            return super().form_valid(form)
        except Exception as e:
            messages.error(self.request, f'Error updating reading: {str(e)}')
            return self.form_invalid(form)


class EBReadingDeleteView(DeleteView):
    """Delete an EB reading"""
    model = EBReading
    template_name = 'stores/reading_confirm_delete.html'
    success_url = reverse_lazy('reading_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'EB reading deleted successfully!')
        return super().delete(request, *args, **kwargs)


# Tariff Rate Views
def tariff_rate_list(request):
    """List all tariff rates"""
    rates = TariffRate.objects.all().order_by('-effective_from', 'unit_type')
    return render(request, 'stores/tariff_list.html', {'rates': rates})
