"""
Models for EB Monitoring System

This module contains the data models for:
- Store: Retail store master data
- TariffRate: Electricity tariff rates for different unit types
- EBReading: Daily electricity readings for stores
"""

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.utils import timezone
from decimal import Decimal


class UserProfile(models.Model):
    """
    User Profile: Extends Django User model with role and store assignment
    
    Roles:
        - ADMIN: Full access to all stores and features
        - STORE_MANAGER: Access only to assigned stores (view & manage)
        - TECHNICIAN: Can only enter EB readings for assigned stores
    """
    
    ROLE_CHOICES = [
        ('ADMIN', 'Admin'),
        ('STORE_MANAGER', 'Store Manager'),
        ('TECHNICIAN', 'Technician'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='TECHNICIAN',
        verbose_name="Role"
    )
    assigned_stores = models.ManyToManyField(
        'Store',
        blank=True,
        related_name='assigned_users',
        verbose_name="Assigned Stores",
        help_text="Stores this user has access to (not applicable for Admin)"
    )
    phone_number = models.CharField(max_length=15, blank=True, verbose_name="Phone Number")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"
    
    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.get_role_display()}"
    
    def is_admin(self):
        """Check if user is admin"""
        return self.role == 'ADMIN'
    
    def is_store_manager(self):
        """Check if user is store manager"""
        return self.role == 'STORE_MANAGER'
    
    def is_technician(self):
        """Check if user is technician"""
        return self.role == 'TECHNICIAN'
    
    def get_accessible_stores(self):
        """Get stores accessible to this user based on role"""
        if self.is_admin():
            return Store.objects.filter(is_active=True)
        else:
            return self.assigned_stores.filter(is_active=True)
    
    def can_access_store(self, store):
        """Check if user can access a specific store"""
        if self.is_admin():
            return True
        return self.assigned_stores.filter(id=store.id).exists()
    
    def can_manage_stores(self):
        """Check if user can create/edit/delete stores"""
        return self.is_admin()
    
    def can_manage_readings(self):
        """Check if user can edit/delete readings"""
        return self.is_admin() or self.is_store_manager()
    
    def can_enter_readings(self):
        """Check if user can enter new readings"""
        return True  # All roles can enter readings for their assigned stores


class Store(models.Model):
    """
    Store Master: Contains retail store information
    
    Attributes:
        store_name: Unique name of the store
        location: Geographic location of the store
        square_feet: Store area in square feet
        eb_type: Type of electricity connection (HT/LT)
        opening_time: Store opening time
        closing_time: Store closing time
        is_active: Whether the store is currently operational
    """
    
    EB_TYPE_CHOICES = [
        ('HT', 'High Tension'),
        ('LT', 'Low Tension'),
    ]
    
    store_name = models.CharField(max_length=200, unique=True, verbose_name="Store Name")
    location = models.CharField(max_length=200, verbose_name="Location")
    square_feet = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name="Square Feet"
    )
    eb_type = models.CharField(
        max_length=2, 
        choices=EB_TYPE_CHOICES, 
        verbose_name="EB Type"
    )
    opening_time = models.TimeField(verbose_name="Opening Time")
    closing_time = models.TimeField(verbose_name="Closing Time")
    is_active = models.BooleanField(default=True, verbose_name="Active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['store_name']
        verbose_name = "Store"
        verbose_name_plural = "Stores"
    
    def __str__(self):
        return f"{self.store_name} ({self.location})"
    
    def clean(self):
        """Validate that closing time is after opening time"""
        if self.opening_time and self.closing_time:
            if self.closing_time <= self.opening_time:
                raise ValidationError({
                    'closing_time': 'Closing time must be after opening time.'
                })


class TariffRate(models.Model):
    """
    Tariff Rate: Electricity pricing for different unit types
    
    Attributes:
        unit_type: Type of electricity unit (Normal/Peak/Non-Peak)
        rate_per_unit: Price per kWh in rupees
        effective_from: Date from which this rate is applicable
        is_active: Whether this rate is currently in use
    """
    
    UNIT_TYPE_CHOICES = [
        ('NORMAL', 'Normal'),
        ('PEAK', 'Peak'),
        ('NON_PEAK', 'Non-Peak'),
    ]
    
    unit_type = models.CharField(
        max_length=10, 
        choices=UNIT_TYPE_CHOICES,
        verbose_name="Unit Type"
    )
    rate_per_unit = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name="Rate per Unit (₹)",
        help_text="Rate in rupees per kWh"
    )
    effective_from = models.DateField(
        verbose_name="Effective From",
        help_text="Date from which this rate is applicable"
    )
    is_active = models.BooleanField(default=True, verbose_name="Active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-effective_from', 'unit_type']
        verbose_name = "Tariff Rate"
        verbose_name_plural = "Tariff Rates"
        unique_together = ['unit_type', 'effective_from']
    
    def __str__(self):
        return f"{self.get_unit_type_display()} - ₹{self.rate_per_unit}/kWh (from {self.effective_from})"


class EBReading(models.Model):
    """
    EB Reading: Daily electricity consumption readings
    
    Attributes:
        store: Foreign key to Store
        reading_date: Date of the reading
        normal_units: Normal electricity units consumed (kWh)
        peak_units: Peak electricity units consumed (kWh)
        non_peak_units: Non-peak electricity units consumed (kWh)
        normal_cost: Calculated cost for normal units
        peak_cost: Calculated cost for peak units
        non_peak_cost: Calculated cost for non-peak units
        total_units: Total units consumed (auto-calculated)
        total_cost: Total cost (auto-calculated)
    """
    
    store = models.ForeignKey(
        Store, 
        on_delete=models.CASCADE, 
        related_name='readings',
        verbose_name="Store"
    )
    reading_date = models.DateField(verbose_name="Reading Date")
    
    # Units consumed
    normal_units = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0'))],
        default=Decimal('0'),
        verbose_name="Normal Units (kWh)"
    )
    peak_units = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0'))],
        default=Decimal('0'),
        verbose_name="Peak Units (kWh)"
    )
    non_peak_units = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0'))],
        default=Decimal('0'),
        verbose_name="Non-Peak Units (kWh)"
    )
    
    # Calculated costs
    normal_cost = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        default=Decimal('0'),
        verbose_name="Normal Cost (₹)"
    )
    peak_cost = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        default=Decimal('0'),
        verbose_name="Peak Cost (₹)"
    )
    non_peak_cost = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        default=Decimal('0'),
        verbose_name="Non-Peak Cost (₹)"
    )
    
    # Totals
    total_units = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        default=Decimal('0'),
        verbose_name="Total Units (kWh)"
    )
    total_cost = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        default=Decimal('0'),
        verbose_name="Total Cost (₹)"
    )
    
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-reading_date', 'store']
        verbose_name = "EB Reading"
        verbose_name_plural = "EB Readings"
        unique_together = ['store', 'reading_date']
        indexes = [
            models.Index(fields=['store', 'reading_date']),
            models.Index(fields=['reading_date']),
        ]
    
    def __str__(self):
        return f"{self.store.store_name} - {self.reading_date} ({self.total_units} kWh)"
    
    def clean(self):
        """Validate that at least one unit type has a value > 0"""
        if (self.normal_units == 0 and 
            self.peak_units == 0 and 
            self.non_peak_units == 0):
            raise ValidationError(
                'At least one unit type (Normal, Peak, or Non-Peak) must have a value greater than 0.'
            )
    
    def calculate_costs(self):
        """
        Calculate costs based on current tariff rates
        This method fetches the applicable tariff rates and calculates costs
        """
        from .services import CalculationService
        
        # Get tariff rates for the reading date
        tariff_rates = CalculationService.get_tariff_rates(self.reading_date)
        
        # Calculate individual costs
        self.normal_cost = self.normal_units * tariff_rates['normal']
        self.peak_cost = self.peak_units * tariff_rates['peak']
        self.non_peak_cost = self.non_peak_units * tariff_rates['non_peak']
        
        # Calculate totals
        self.total_units = self.normal_units + self.peak_units + self.non_peak_units
        self.total_cost = self.normal_cost + self.peak_cost + self.non_peak_cost
    
    def save(self, *args, **kwargs):
        """Override save to auto-calculate costs before saving"""
        self.calculate_costs()
        super().save(*args, **kwargs)
    
    @property
    def cost_per_sqft(self):
        """Calculate cost per square foot for this reading"""
        if self.store.square_feet > 0:
            return self.total_cost / self.store.square_feet
        return Decimal('0')
    
    @property
    def peak_percentage(self):
        """Calculate percentage of peak units in total consumption"""
        if self.total_units > 0:
            return (self.peak_units / self.total_units) * 100
        return Decimal('0')
