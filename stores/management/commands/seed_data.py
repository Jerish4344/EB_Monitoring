"""
Management command to seed sample data for EB Monitoring System
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from decimal import Decimal
from datetime import datetime, timedelta
import random

from stores.models import Store, TariffRate, EBReading


class Command(BaseCommand):
    help = 'Seeds the database with sample data for EB Monitoring System'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing data...')
            EBReading.objects.all().delete()
            Store.objects.all().delete()
            TariffRate.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('✓ Data cleared'))

        # Create Tariff Rates
        self.stdout.write('Creating tariff rates...')
        tariff_rates = [
            {
                'unit_type': 'NORMAL',
                'rate_per_unit': Decimal('7.9'),
                'effective_from': datetime(2024, 1, 1).date(),
                'is_active': True
            },
            {
                'unit_type': 'PEAK',
                'rate_per_unit': Decimal('11.85'),
                'effective_from': datetime(2024, 1, 1).date(),
                'is_active': True
            },
            {
                'unit_type': 'NON_PEAK',
                'rate_per_unit': Decimal('5.925'),
                'effective_from': datetime(2024, 1, 1).date(),
                'is_active': True
            },
        ]
        
        for rate_data in tariff_rates:
            TariffRate.objects.get_or_create(**rate_data)
        
        self.stdout.write(self.style.SUCCESS(f'✓ Created {len(tariff_rates)} tariff rates'))

        # Create Stores (based on provided Excel data)
        self.stdout.write('Creating stores...')
        stores_data = [
            {
                'store_name': 'ATK STORE',
                'location': 'Attakulangara',
                'square_feet': Decimal('111127'),
                'eb_type': 'HT',
                'opening_time': '09:00',
                'closing_time': '21:00',
            },
            {
                'store_name': 'ATL SM',
                'location': 'Attingal',
                'square_feet': Decimal('34769'),
                'eb_type': 'HT',
                'opening_time': '09:00',
                'closing_time': '21:00',
            },
            {
                'store_name': 'EKL STORE & WH',
                'location': 'Enchakkal',
                'square_feet': Decimal('23702'),
                'eb_type': 'HT',
                'opening_time': '09:00',
                'closing_time': '21:00',
            },
            {
                'store_name': 'PKD STORE SHOP NO-3 & 7',
                'location': 'Pazhavangadi',
                'square_feet': Decimal('17963'),
                'eb_type': 'HT',
                'opening_time': '09:00',
                'closing_time': '21:00',
            },
            {
                'store_name': 'TML HM',
                'location': 'Thirumala',
                'square_feet': Decimal('40000'),
                'eb_type': 'HT',
                'opening_time': '09:00',
                'closing_time': '21:00',
            },
            {
                'store_name': 'ULR SM',
                'location': 'Ulloor',
                'square_feet': Decimal('9820'),
                'eb_type': 'HT',
                'opening_time': '09:00',
                'closing_time': '21:00',
            },
            {
                'store_name': 'NTK FS',
                'location': 'Neyyattinkara',
                'square_feet': Decimal('18856'),
                'eb_type': 'HT',
                'opening_time': '09:00',
                'closing_time': '21:00',
            },
            {
                'store_name': 'KPK SM',
                'location': 'Kudappanakunnu',
                'square_feet': Decimal('10000'),
                'eb_type': 'HT',
                'opening_time': '09:00',
                'closing_time': '21:00',
            },
            {
                'store_name': 'KTK FS',
                'location': 'Kattakada',
                'square_feet': Decimal('16500'),
                'eb_type': 'HT',
                'opening_time': '09:00',
                'closing_time': '21:00',
            },
            {
                'store_name': 'KPM HM',
                'location': 'Kaniyapuram',
                'square_feet': Decimal('18000'),
                'eb_type': 'HT',
                'opening_time': '09:00',
                'closing_time': '21:00',
            },
            {
                'store_name': 'VLM SM',
                'location': 'Vellayambalam',
                'square_feet': Decimal('7600'),
                'eb_type': 'LT',
                'opening_time': '09:00',
                'closing_time': '21:00',
            },
            {
                'store_name': 'KKM ML',
                'location': 'Karakkaramandapam',
                'square_feet': Decimal('1300'),
                'eb_type': 'LT',
                'opening_time': '09:00',
                'closing_time': '21:00',
            },
            {
                'store_name': 'PCH HM',
                'location': 'Panachamoodu',
                'square_feet': Decimal('20000'),
                'eb_type': 'LT',
                'opening_time': '09:00',
                'closing_time': '21:00',
            },
            {
                'store_name': 'VAM SM',
                'location': 'Vallam',
                'square_feet': Decimal('7000'),
                'eb_type': 'LT',
                'opening_time': '09:00',
                'closing_time': '21:00',
            },
            {
                'store_name': 'MOT HM',
                'location': 'Vallakadavu',
                'square_feet': Decimal('31363'),
                'eb_type': 'LT',
                'opening_time': '10:00',
                'closing_time': '22:00',
            },
            {
                'store_name': 'NMD SM',
                'location': 'Nedumangad',
                'square_feet': Decimal('5000'),
                'eb_type': 'LT',
                'opening_time': '09:00',
                'closing_time': '21:00',
            },
        ]
        
        created_stores = []
        for store_data in stores_data:
            store, created = Store.objects.get_or_create(
                store_name=store_data['store_name'],
                defaults=store_data
            )
            created_stores.append(store)
        
        self.stdout.write(self.style.SUCCESS(f'✓ Created {len(created_stores)} stores'))

        # Create EB Readings for the last 6 months
        self.stdout.write('Creating EB readings...')
        
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=180)  # Last 6 months
        
        readings_created = 0
        current_date = start_date
        
        while current_date <= end_date:
            for store in created_stores:
                # Generate random but realistic readings
                # Larger stores consume more electricity
                size_factor = float(store.square_feet) / 10000
                
                normal_units = Decimal(str(round(random.uniform(50, 150) * size_factor, 2)))
                peak_units = Decimal(str(round(random.uniform(20, 60) * size_factor, 2)))
                non_peak_units = Decimal(str(round(random.uniform(30, 80) * size_factor, 2)))
                
                reading, created = EBReading.objects.get_or_create(
                    store=store,
                    reading_date=current_date,
                    defaults={
                        'normal_units': normal_units,
                        'peak_units': peak_units,
                        'non_peak_units': non_peak_units,
                    }
                )
                
                if created:
                    readings_created += 1
            
            current_date += timedelta(days=1)
        
        self.stdout.write(self.style.SUCCESS(f'✓ Created {readings_created} EB readings'))
        
        self.stdout.write(self.style.SUCCESS('\n✓ Database seeded successfully!'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(tariff_rates)} tariff rates'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(created_stores)} stores'))
        self.stdout.write(self.style.SUCCESS(f'  - {readings_created} EB readings'))
