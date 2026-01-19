"""
Management command to seed sample users with different roles
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from stores.models import UserProfile, Store


class Command(BaseCommand):
    help = 'Seeds sample users with different roles for testing'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding sample users...')
        
        # Create Admin user
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'first_name': 'Admin',
                'last_name': 'User',
                'email': 'admin@ebmonitoring.com',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS(f'Created admin user: {admin_user.username}'))
        
        # Create or update admin profile
        admin_profile, created = UserProfile.objects.get_or_create(
            user=admin_user,
            defaults={
                'role': 'ADMIN',
                'phone_number': '+91-9876543210'
            }
        )
        if not created:
            admin_profile.role = 'ADMIN'
            admin_profile.save()
        
        # Create Store Manager user
        manager_user, created = User.objects.get_or_create(
            username='manager1',
            defaults={
                'first_name': 'John',
                'last_name': 'Manager',
                'email': 'manager@ebmonitoring.com'
            }
        )
        if created:
            manager_user.set_password('manager123')
            manager_user.save()
            self.stdout.write(self.style.SUCCESS(f'Created manager user: {manager_user.username}'))
        
        # Create or update manager profile
        manager_profile, created = UserProfile.objects.get_or_create(
            user=manager_user,
            defaults={
                'role': 'STORE_MANAGER',
                'phone_number': '+91-9876543211'
            }
        )
        if not created:
            manager_profile.role = 'STORE_MANAGER'
            manager_profile.save()
        
        # Assign first 3 stores to manager
        stores = Store.objects.all()[:3]
        if stores:
            manager_profile.assigned_stores.set(stores)
            self.stdout.write(self.style.SUCCESS(
                f'Assigned {stores.count()} stores to {manager_user.username}'
            ))
        
        # Create Technician user
        tech_user, created = User.objects.get_or_create(
            username='technician1',
            defaults={
                'first_name': 'Mike',
                'last_name': 'Technician',
                'email': 'technician@ebmonitoring.com'
            }
        )
        if created:
            tech_user.set_password('tech123')
            tech_user.save()
            self.stdout.write(self.style.SUCCESS(f'Created technician user: {tech_user.username}'))
        
        # Create or update technician profile
        tech_profile, created = UserProfile.objects.get_or_create(
            user=tech_user,
            defaults={
                'role': 'TECHNICIAN',
                'phone_number': '+91-9876543212'
            }
        )
        if not created:
            tech_profile.role = 'TECHNICIAN'
            tech_profile.save()
        
        # Assign first store to technician
        first_store = Store.objects.first()
        if first_store:
            tech_profile.assigned_stores.set([first_store])
            self.stdout.write(self.style.SUCCESS(
                f'Assigned 1 store to {tech_user.username}'
            ))
        
        self.stdout.write(self.style.SUCCESS('\n' + '='*50))
        self.stdout.write(self.style.SUCCESS('Sample users created successfully!'))
        self.stdout.write(self.style.SUCCESS('='*50))
        self.stdout.write(self.style.SUCCESS('\nLogin credentials:'))
        self.stdout.write(self.style.SUCCESS('1. Admin:'))
        self.stdout.write(self.style.WARNING('   Username: admin'))
        self.stdout.write(self.style.WARNING('   Password: admin123'))
        self.stdout.write(self.style.WARNING('   Access: All stores'))
        
        self.stdout.write(self.style.SUCCESS('\n2. Store Manager:'))
        self.stdout.write(self.style.WARNING('   Username: manager1'))
        self.stdout.write(self.style.WARNING('   Password: manager123'))
        self.stdout.write(self.style.WARNING(f'   Access: {stores.count()} stores'))
        
        self.stdout.write(self.style.SUCCESS('\n3. Technician:'))
        self.stdout.write(self.style.WARNING('   Username: technician1'))
        self.stdout.write(self.style.WARNING('   Password: tech123'))
        self.stdout.write(self.style.WARNING('   Access: 1 store'))
        self.stdout.write(self.style.SUCCESS('='*50 + '\n'))
