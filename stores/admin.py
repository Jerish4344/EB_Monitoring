"""
Django Admin configuration for EB Monitoring System
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from .models import Store, TariffRate, EBReading, UserProfile


class UserProfileInline(admin.StackedInline):
    """Inline admin for UserProfile"""
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'User Profile'
    filter_horizontal = ('assigned_stores',)
    fieldsets = (
        ('Role & Access', {
            'fields': ('role', 'assigned_stores', 'phone_number')
        }),
    )


class UserAdmin(BaseUserAdmin):
    """Extended User admin with profile"""
    inlines = (UserProfileInline,)
    list_display = ['username', 'email', 'first_name', 'last_name', 'get_role', 'is_staff']
    
    def get_role(self, obj):
        """Display user role"""
        if hasattr(obj, 'profile'):
            role = obj.profile.get_role_display()
            colors = {
                'Admin': '#dc3545',
                'Store Manager': '#0d6efd',
                'Technician': '#198754'
            }
            color = colors.get(role, '#6c757d')
            return format_html(
                '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
                color, role
            )
        return format_html(
            '<span style="background-color: #6c757d; color: white; padding: 3px 10px; border-radius: 3px;">No Profile</span>'
        )
    get_role.short_description = 'Role'


# Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Admin interface for UserProfile model"""
    
    list_display = ['user', 'role_badge', 'phone_number', 'store_count', 'created_at']
    list_filter = ['role', 'created_at']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'phone_number']
    filter_horizontal = ('assigned_stores',)
    ordering = ['role', 'user__username']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Role & Permissions', {
            'fields': ('role',)
        }),
        ('Store Assignment', {
            'fields': ('assigned_stores',),
            'description': 'Select stores this user can access (not applicable for Admin role)'
        }),
        ('Contact Information', {
            'fields': ('phone_number',)
        }),
    )
    
    def role_badge(self, obj):
        """Display colored badge for role"""
        colors = {
            'ADMIN': '#dc3545',
            'STORE_MANAGER': '#0d6efd',
            'TECHNICIAN': '#198754'
        }
        color = colors.get(obj.role, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            color, obj.get_role_display()
        )
    role_badge.short_description = 'Role'
    
    def store_count(self, obj):
        """Display number of assigned stores"""
        if obj.is_admin():
            return format_html('<span style="color: #dc3545; font-weight: bold;">All Stores</span>')
        count = obj.assigned_stores.count()
        return format_html('<span>{} store(s)</span>', count)
    store_count.short_description = 'Access'


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    """Admin interface for Store model"""
    
    list_display = [
        'store_name', 'location', 'square_feet', 'eb_type', 
        'opening_time', 'closing_time', 'is_active_badge', 'created_at'
    ]
    list_filter = ['eb_type', 'is_active', 'location']
    search_fields = ['store_name', 'location']
    ordering = ['store_name']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('store_name', 'location', 'square_feet')
        }),
        ('Electrical Details', {
            'fields': ('eb_type',)
        }),
        ('Operating Hours', {
            'fields': ('opening_time', 'closing_time')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )
    
    def is_active_badge(self, obj):
        """Display colored badge for active status"""
        if obj.is_active:
            return format_html(
                '<span style="background-color: #28a745; color: white; padding: 3px 10px; border-radius: 3px;">Active</span>'
            )
        return format_html(
            '<span style="background-color: #dc3545; color: white; padding: 3px 10px; border-radius: 3px;">Inactive</span>'
        )
    is_active_badge.short_description = 'Status'


@admin.register(TariffRate)
class TariffRateAdmin(admin.ModelAdmin):
    """Admin interface for TariffRate model"""
    
    list_display = [
        'unit_type', 'rate_per_unit', 'effective_from', 
        'is_active_badge', 'created_at'
    ]
    list_filter = ['unit_type', 'is_active', 'effective_from']
    search_fields = ['unit_type']
    ordering = ['-effective_from', 'unit_type']
    date_hierarchy = 'effective_from'
    
    fieldsets = (
        ('Tariff Details', {
            'fields': ('unit_type', 'rate_per_unit', 'effective_from')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )
    
    def is_active_badge(self, obj):
        """Display colored badge for active status"""
        if obj.is_active:
            return format_html(
                '<span style="background-color: #28a745; color: white; padding: 3px 10px; border-radius: 3px;">Active</span>'
            )
        return format_html(
            '<span style="background-color: #dc3545; color: white; padding: 3px 10px; border-radius: 3px;">Inactive</span>'
        )
    is_active_badge.short_description = 'Status'


@admin.register(EBReading)
class EBReadingAdmin(admin.ModelAdmin):
    """Admin interface for EBReading model"""
    
    list_display = [
        'store', 'reading_date', 'total_units_display', 
        'total_cost_display', 'peak_percentage_display', 'created_at'
    ]
    list_filter = ['reading_date', 'store__eb_type', 'store']
    search_fields = ['store__store_name', 'notes']
    ordering = ['-reading_date', 'store']
    date_hierarchy = 'reading_date'
    readonly_fields = [
        'normal_cost', 'peak_cost', 'non_peak_cost', 
        'total_units', 'total_cost', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('Reading Information', {
            'fields': ('store', 'reading_date')
        }),
        ('Units Consumed (kWh)', {
            'fields': ('normal_units', 'peak_units', 'non_peak_units')
        }),
        ('Calculated Costs (₹)', {
            'fields': ('normal_cost', 'peak_cost', 'non_peak_cost'),
            'classes': ('collapse',)
        }),
        ('Totals', {
            'fields': ('total_units', 'total_cost')
        }),
        ('Additional Information', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def total_units_display(self, obj):
        """Display total units with formatting"""
        return format_html(
            '<strong>{:.2f}</strong> kWh',
            obj.total_units
        )
    total_units_display.short_description = 'Total Units'
    
    def total_cost_display(self, obj):
        """Display total cost with formatting"""
        return format_html(
            '<strong>₹{:.2f}</strong>',
            obj.total_cost
        )
    total_cost_display.short_description = 'Total Cost'
    
    def peak_percentage_display(self, obj):
        """Display peak percentage with color coding"""
        percentage = obj.peak_percentage
        color = '#28a745' if percentage < 30 else '#ffc107' if percentage < 50 else '#dc3545'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{:.1f}%</span>',
            color, percentage
        )
    peak_percentage_display.short_description = 'Peak %'
    
    def save_model(self, request, obj, form, change):
        """Auto-calculate costs before saving"""
        obj.calculate_costs()
        super().save_model(request, obj, form, change)


# Customize admin site headers
admin.site.site_header = "EB Monitoring System Administration"
admin.site.site_title = "EB Monitoring Admin"
admin.site.index_title = "Welcome to EB Monitoring System"
