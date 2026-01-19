"""
Tests for EB Monitoring System
"""

from django.test import TestCase
from django.core.exceptions import ValidationError
from decimal import Decimal
from datetime import datetime, time

from .models import Store, TariffRate, EBReading


class StoreModelTest(TestCase):
    """Test cases for Store model"""
    
    def setUp(self):
        self.store = Store.objects.create(
            store_name='Test Store',
            location='Test Location',
            square_feet=Decimal('10000.00'),
            eb_type='HT',
            opening_time=time(9, 0),
            closing_time=time(21, 0),
            is_active=True
        )
    
    def test_store_creation(self):
        """Test store is created correctly"""
        self.assertEqual(self.store.store_name, 'Test Store')
        self.assertEqual(self.store.eb_type, 'HT')
        self.assertTrue(self.store.is_active)
    
    def test_store_string_representation(self):
        """Test store __str__ method"""
        expected = 'Test Store (Test Location)'
        self.assertEqual(str(self.store), expected)
    
    def test_invalid_closing_time(self):
        """Test validation for closing time before opening time"""
        store = Store(
            store_name='Invalid Store',
            location='Test',
            square_feet=Decimal('1000'),
            eb_type='LT',
            opening_time=time(21, 0),
            closing_time=time(9, 0),
        )
        with self.assertRaises(ValidationError):
            store.full_clean()


class TariffRateModelTest(TestCase):
    """Test cases for TariffRate model"""
    
    def test_tariff_creation(self):
        """Test tariff rate is created correctly"""
        tariff = TariffRate.objects.create(
            unit_type='NORMAL',
            rate_per_unit=Decimal('7.9'),
            effective_from=datetime(2024, 1, 1).date(),
            is_active=True
        )
        self.assertEqual(tariff.unit_type, 'NORMAL')
        self.assertEqual(tariff.rate_per_unit, Decimal('7.9'))


class EBReadingModelTest(TestCase):
    """Test cases for EBReading model"""
    
    def setUp(self):
        self.store = Store.objects.create(
            store_name='Test Store',
            location='Test Location',
            square_feet=Decimal('10000.00'),
            eb_type='HT',
            opening_time=time(9, 0),
            closing_time=time(21, 0),
        )
        
        # Create tariff rates
        TariffRate.objects.create(
            unit_type='NORMAL',
            rate_per_unit=Decimal('7.9'),
            effective_from=datetime(2024, 1, 1).date(),
            is_active=True
        )
        TariffRate.objects.create(
            unit_type='PEAK',
            rate_per_unit=Decimal('11.85'),
            effective_from=datetime(2024, 1, 1).date(),
            is_active=True
        )
        TariffRate.objects.create(
            unit_type='NON_PEAK',
            rate_per_unit=Decimal('5.925'),
            effective_from=datetime(2024, 1, 1).date(),
            is_active=True
        )
    
    def test_reading_creation_and_cost_calculation(self):
        """Test reading creation and automatic cost calculation"""
        reading = EBReading.objects.create(
            store=self.store,
            reading_date=datetime(2024, 1, 15).date(),
            normal_units=Decimal('100'),
            peak_units=Decimal('50'),
            non_peak_units=Decimal('30'),
        )
        
        # Check total units
        self.assertEqual(reading.total_units, Decimal('180'))
        
        # Check costs are calculated
        self.assertGreater(reading.total_cost, 0)
        self.assertGreater(reading.normal_cost, 0)
        self.assertGreater(reading.peak_cost, 0)
        self.assertGreater(reading.non_peak_cost, 0)
    
    def test_reading_peak_percentage(self):
        """Test peak percentage calculation"""
        reading = EBReading.objects.create(
            store=self.store,
            reading_date=datetime(2024, 1, 15).date(),
            normal_units=Decimal('100'),
            peak_units=Decimal('50'),
            non_peak_units=Decimal('50'),
        )
        
        # Peak percentage should be 25% (50/200)
        self.assertEqual(reading.peak_percentage, Decimal('25'))
    
    def test_reading_cost_per_sqft(self):
        """Test cost per square foot calculation"""
        reading = EBReading.objects.create(
            store=self.store,
            reading_date=datetime(2024, 1, 15).date(),
            normal_units=Decimal('100'),
            peak_units=Decimal('50'),
            non_peak_units=Decimal('30'),
        )
        
        # Should have a cost per sqft
        self.assertGreater(reading.cost_per_sqft, 0)
    
    def test_duplicate_reading_validation(self):
        """Test that duplicate readings for same store and date are prevented"""
        EBReading.objects.create(
            store=self.store,
            reading_date=datetime(2024, 1, 15).date(),
            normal_units=Decimal('100'),
            peak_units=Decimal('50'),
            non_peak_units=Decimal('30'),
        )
        
        # Trying to create another reading for same store and date should fail
        with self.assertRaises(Exception):
            EBReading.objects.create(
                store=self.store,
                reading_date=datetime(2024, 1, 15).date(),
                normal_units=Decimal('80'),
                peak_units=Decimal('40'),
                non_peak_units=Decimal('20'),
            )
