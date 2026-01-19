"""
Calculation Services for EB Monitoring System

This module provides reusable calculation services for:
- Tariff rate retrieval
- Cost calculations
- Monthly aggregations
- KPI calculations
"""

from decimal import Decimal
from django.db.models import Sum, Avg, Q
from datetime import datetime
from .models import TariffRate, EBReading, Store


class CalculationService:
    """Service class for all EB-related calculations"""
    
    @staticmethod
    def get_tariff_rates(date):
        """
        Get applicable tariff rates for a given date
        
        Args:
            date: Date for which to fetch rates
            
        Returns:
            dict: Dictionary with 'normal', 'peak', 'non_peak' rates
        """
        rates = {
            'normal': Decimal('7.9'),  # Default fallback
            'peak': Decimal('11.85'),
            'non_peak': Decimal('5.925')
        }
        
        # Get the most recent active rates before or on the given date
        for unit_type in ['NORMAL', 'PEAK', 'NON_PEAK']:
            tariff = TariffRate.objects.filter(
                unit_type=unit_type,
                effective_from__lte=date,
                is_active=True
            ).order_by('-effective_from').first()
            
            if tariff:
                key = unit_type.lower()
                rates[key] = tariff.rate_per_unit
        
        return rates
    
    @staticmethod
    def get_monthly_data(store_id=None, year=None, month=None, eb_type=None, accessible_stores=None):
        """
        Get monthly aggregated data for dashboard
        
        Args:
            store_id: Filter by specific store (optional)
            year: Year to filter (default: current year)
            month: Month to filter (default: current month)
            eb_type: Filter by EB type HT/LT (optional)
            accessible_stores: Queryset of stores user has access to (for role-based filtering)
            
        Returns:
            dict: Aggregated monthly data with KPIs
        """
        if not year or not month:
            now = datetime.now()
            year = year or now.year
            month = month or now.month
        
        # Base queryset
        queryset = EBReading.objects.filter(
            reading_date__year=year,
            reading_date__month=month
        )
        
        # Apply role-based filtering
        if accessible_stores is not None:
            queryset = queryset.filter(store__in=accessible_stores)
        
        # Apply filters
        if store_id:
            queryset = queryset.filter(store_id=store_id)
        
        if eb_type:
            queryset = queryset.filter(store__eb_type=eb_type)
        
        # Aggregate data
        aggregates = queryset.aggregate(
            total_normal_units=Sum('normal_units'),
            total_peak_units=Sum('peak_units'),
            total_non_peak_units=Sum('non_peak_units'),
            total_units=Sum('total_units'),
            total_cost=Sum('total_cost'),
        )
        
        # Calculate KPIs
        total_units = aggregates['total_units'] or Decimal('0')
        total_cost = aggregates['total_cost'] or Decimal('0')
        total_peak_units = aggregates['total_peak_units'] or Decimal('0')
        
        # Get total square feet for stores in the filtered data
        store_ids = queryset.values_list('store_id', flat=True).distinct()
        total_sqft = Store.objects.filter(id__in=store_ids).aggregate(
            total=Sum('square_feet')
        )['total'] or Decimal('0')
        
        # Calculate average cost per sqft
        avg_cost_per_sqft = Decimal('0')
        if total_sqft > 0:
            avg_cost_per_sqft = total_cost / total_sqft
        
        # Calculate peak consumption percentage
        peak_percentage = Decimal('0')
        if total_units > 0:
            peak_percentage = (total_peak_units / total_units) * 100
        
        return {
            'total_normal_units': aggregates['total_normal_units'] or Decimal('0'),
            'total_peak_units': total_peak_units,
            'total_non_peak_units': aggregates['total_non_peak_units'] or Decimal('0'),
            'total_units': total_units,
            'total_cost': total_cost,
            'avg_cost_per_sqft': avg_cost_per_sqft,
            'peak_percentage': peak_percentage,
            'year': year,
            'month': month,
        }
    
    @staticmethod
    def get_store_wise_data(year, month, accessible_stores=None):
        """
        Get store-wise breakdown for the given month
        
        Args:
            year: Year
            month: Month
            accessible_stores: Queryset of stores user has access to (for role-based filtering)
            
        Returns:
            list: List of dictionaries with store-wise data
        """
        if accessible_stores is not None:
            stores = accessible_stores
        else:
            stores = Store.objects.filter(is_active=True)
        store_data = []
        
        for store in stores:
            readings = EBReading.objects.filter(
                store=store,
                reading_date__year=year,
                reading_date__month=month
            )
            
            aggregates = readings.aggregate(
                total_units=Sum('total_units'),
                total_cost=Sum('total_cost'),
                total_peak_units=Sum('peak_units'),
            )
            
            total_units = aggregates['total_units'] or Decimal('0')
            total_cost = aggregates['total_cost'] or Decimal('0')
            total_peak_units = aggregates['total_peak_units'] or Decimal('0')
            
            cost_per_sqft = Decimal('0')
            if store.square_feet > 0:
                cost_per_sqft = total_cost / store.square_feet
            
            peak_percentage = Decimal('0')
            if total_units > 0:
                peak_percentage = (total_peak_units / total_units) * 100
            
            store_data.append({
                'store': store,
                'total_units': total_units,
                'total_cost': total_cost,
                'cost_per_sqft': cost_per_sqft,
                'peak_percentage': peak_percentage,
            })
        
        return store_data
    
    @staticmethod
    def get_monthly_trend(store_id=None, months=6, accessible_stores=None):
        """
        Get monthly trend data for line chart
        
        Args:
            store_id: Filter by store (optional)
            months: Number of months to fetch (default: 6)
            accessible_stores: Queryset of stores user has access to (for role-based filtering)
            
        Returns:
            list: List of monthly data points
        """
        from datetime import datetime, timedelta
        from dateutil.relativedelta import relativedelta
        
        end_date = datetime.now().date()
        start_date = end_date - relativedelta(months=months-1)
        start_date = start_date.replace(day=1)
        
        trend_data = []
        current_date = start_date
        
        while current_date <= end_date:
            queryset = EBReading.objects.filter(
                reading_date__year=current_date.year,
                reading_date__month=current_date.month
            )
            
            # Apply role-based filtering
            if accessible_stores is not None:
                queryset = queryset.filter(store__in=accessible_stores)
            
            if store_id:
                queryset = queryset.filter(store_id=store_id)
            
            total_cost = queryset.aggregate(total=Sum('total_cost'))['total'] or Decimal('0')
            total_units = queryset.aggregate(total=Sum('total_units'))['total'] or Decimal('0')
            
            trend_data.append({
                'month': current_date.strftime('%b %Y'),
                'cost': float(total_cost),
                'units': float(total_units),
            })
            
            current_date = current_date + relativedelta(months=1)
        
        return trend_data
