"""
Management command to seed the database with sample data for development.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from marketplace.models import Carrier, ShipmentRequest, Quote, Tracking
import datetime


class Command(BaseCommand):
    help = 'Seeds the database with sample logistics data'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')

        # Create shipper users
        shipper1, _ = User.objects.get_or_create(username='john_shipper', defaults={
            'first_name': 'John', 'last_name': 'Smith', 'email': 'john@example.com',
        })
        shipper1.set_password('password123')
        shipper1.save()

        shipper2, _ = User.objects.get_or_create(username='alice_shipper', defaults={
            'first_name': 'Alice', 'last_name': 'Johnson', 'email': 'alice@example.com',
        })
        shipper2.set_password('password123')
        shipper2.save()

        # Create carrier users
        carrier_user1, _ = User.objects.get_or_create(username='rapid_logistics', defaults={
            'first_name': 'Rapid', 'last_name': 'Logistics', 'email': 'rapid@example.com',
        })
        carrier_user1.set_password('password123')
        carrier_user1.save()

        carrier_user2, _ = User.objects.get_or_create(username='swift_movers', defaults={
            'first_name': 'Swift', 'last_name': 'Movers', 'email': 'swift@example.com',
        })
        carrier_user2.set_password('password123')
        carrier_user2.save()

        carrier_user3, _ = User.objects.get_or_create(username='air_express', defaults={
            'first_name': 'Air', 'last_name': 'Express', 'email': 'air@example.com',
        })
        carrier_user3.set_password('password123')
        carrier_user3.save()

        # Create carrier profiles
        c1, _ = Carrier.objects.get_or_create(user=carrier_user1, defaults={
            'company_name': 'Rapid Logistics Inc.',
            'phone': '+1 555-0101',
            'address': '123 Warehouse Rd, Los Angeles, CA',
            'vehicle_type': 'truck',
            'vehicle_capacity_kg': 5000,
            'license_number': 'TRK-001234',
            'rating': 4.7,
            'total_deliveries': 142,
            'is_available': True,
        })

        c2, _ = Carrier.objects.get_or_create(user=carrier_user2, defaults={
            'company_name': 'Swift Movers LLC',
            'phone': '+1 555-0202',
            'address': '456 Freight Ave, Chicago, IL',
            'vehicle_type': 'van',
            'vehicle_capacity_kg': 1200,
            'license_number': 'VAN-005678',
            'rating': 4.5,
            'total_deliveries': 87,
            'is_available': True,
        })

        c3, _ = Carrier.objects.get_or_create(user=carrier_user3, defaults={
            'company_name': 'Air Express Couriers',
            'phone': '+1 555-0303',
            'address': '789 Cargo Blvd, Miami, FL',
            'vehicle_type': 'plane',
            'vehicle_capacity_kg': 800,
            'license_number': 'AIR-009012',
            'rating': 4.9,
            'total_deliveries': 312,
            'is_available': True,
        })

        today = datetime.date.today()

        # Shipment 1 – pending, no quotes
        s1, _ = ShipmentRequest.objects.get_or_create(
            title='Industrial Machinery Parts',
            shipper=shipper1,
            defaults={
                'cargo_type': 'general',
                'description': 'Heavy machinery components for factory installation.',
                'weight_kg': 2500,
                'pickup_address': '100 Factory St',
                'pickup_city': 'Detroit',
                'pickup_date': today + datetime.timedelta(days=3),
                'delivery_address': '200 Plant Rd',
                'delivery_city': 'Chicago',
                'delivery_deadline': today + datetime.timedelta(days=10),
                'status': 'pending',
                'budget': 1800.00,
            }
        )

        # Shipment 2 – quoted
        s2, _ = ShipmentRequest.objects.get_or_create(
            title='Electronics Shipment – Batch Q4',
            shipper=shipper2,
            defaults={
                'cargo_type': 'electronics',
                'description': 'Consumer electronics for retail stores.',
                'weight_kg': 350,
                'pickup_address': '55 Tech Park',
                'pickup_city': 'San Jose',
                'pickup_date': today + datetime.timedelta(days=2),
                'delivery_address': '99 Retail Plaza',
                'delivery_city': 'Los Angeles',
                'delivery_deadline': today + datetime.timedelta(days=5),
                'status': 'quoted',
                'budget': 620.00,
            }
        )
        Quote.objects.get_or_create(shipment=s2, carrier=c1, defaults={
            'price': 580, 'estimated_days': 2, 'notes': 'Express lane available.', 'status': 'pending'
        })
        Quote.objects.get_or_create(shipment=s2, carrier=c2, defaults={
            'price': 490, 'estimated_days': 3, 'notes': 'Standard delivery.', 'status': 'pending'
        })

        # Shipment 3 – in transit
        s3, _ = ShipmentRequest.objects.get_or_create(
            title='Perishable Goods – Restaurant Supply',
            shipper=shipper1,
            defaults={
                'cargo_type': 'perishable',
                'description': 'Fresh produce and dairy.',
                'weight_kg': 600,
                'pickup_address': '10 Farm Rd',
                'pickup_city': 'Sacramento',
                'pickup_date': today - datetime.timedelta(days=1),
                'delivery_address': '88 Restaurant Row',
                'delivery_city': 'San Francisco',
                'delivery_deadline': today + datetime.timedelta(days=1),
                'status': 'in_transit',
                'assigned_carrier': c2,
                'budget': 350.00,
            }
        )
        Tracking.objects.get_or_create(
            shipment=s3,
            status='Picked Up',
            defaults={'location': 'Sacramento Depot', 'notes': 'All items loaded and secured.'}
        )
        Tracking.objects.get_or_create(
            shipment=s3,
            status='In Transit',
            defaults={'location': 'I-80 Highway, Davis', 'notes': 'On schedule.'}
        )

        # Shipment 4 – delivered
        s4, _ = ShipmentRequest.objects.get_or_create(
            title='Office Furniture Move',
            shipper=shipper2,
            defaults={
                'cargo_type': 'furniture',
                'description': 'Desks, chairs, and cabinets.',
                'weight_kg': 900,
                'pickup_address': '5 Corporate Park',
                'pickup_city': 'Austin',
                'pickup_date': today - datetime.timedelta(days=5),
                'delivery_address': '12 New HQ Blvd',
                'delivery_city': 'Houston',
                'delivery_deadline': today - datetime.timedelta(days=2),
                'status': 'delivered',
                'assigned_carrier': c1,
                'budget': 750.00,
            }
        )

        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))
        self.stdout.write('Demo accounts (password: password123):')
        self.stdout.write('  Shippers: john_shipper, alice_shipper')
        self.stdout.write('  Carriers: rapid_logistics, swift_movers, air_express')
