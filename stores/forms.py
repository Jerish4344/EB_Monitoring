"""
Forms for EB Monitoring System
"""

from django import forms
from django.core.exceptions import ValidationError
from .models import Store, EBReading, TariffRate
import datetime


class StoreForm(forms.ModelForm):
    """Form for creating/updating stores"""
    
    class Meta:
        model = Store
        fields = [
            'store_name', 'location', 'square_feet', 'eb_type',
            'opening_time', 'closing_time', 'is_active'
        ]
        widgets = {
            'store_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter store name'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter location'
            }),
            'square_feet': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter square feet'
            }),
            'eb_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'opening_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'closing_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }


class EBReadingForm(forms.ModelForm):
    """Form for creating/updating EB readings"""
    
    class Meta:
        model = EBReading
        fields = [
            'store', 'reading_date', 'normal_units', 
            'peak_units', 'non_peak_units', 'notes'
        ]
        widgets = {
            'store': forms.Select(attrs={
                'class': 'form-select'
            }),
            'reading_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'normal_units': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01'
            }),
            'peak_units': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01'
            }),
            'non_peak_units': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Optional notes...'
            }),
        }
    
    def clean(self):
        """Validate that there's no duplicate entry for store and date"""
        cleaned_data = super().clean()
        store = cleaned_data.get('store')
        reading_date = cleaned_data.get('reading_date')
        
        if store and reading_date:
            # Check for existing reading (exclude current instance if updating)
            existing = EBReading.objects.filter(
                store=store,
                reading_date=reading_date
            )
            
            # If updating, exclude current instance
            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            
            if existing.exists():
                raise ValidationError(
                    f'A reading for {store.store_name} on {reading_date} already exists.'
                )
        
        return cleaned_data


class DashboardFilterForm(forms.Form):
    """Form for filtering dashboard data"""
    
    MONTH_CHOICES = [
        (1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'),
        (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'),
        (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')
    ]
    
    EB_TYPE_CHOICES = [
        ('', 'All Types'),
        ('HT', 'High Tension'),
        ('LT', 'Low Tension'),
    ]
    
    year = forms.IntegerField(
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Year'
        })
    )
    
    month = forms.ChoiceField(
        choices=MONTH_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    store = forms.ModelChoiceField(
        queryset=Store.objects.filter(is_active=True).order_by('store_name'),
        required=False,
        empty_label='All Stores',
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    eb_type = forms.ChoiceField(
        choices=EB_TYPE_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
