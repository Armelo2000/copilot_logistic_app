import datetime

from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse

from .models import Carrier, ShipmentRequest, Quote, Tracking


# ────────────────────────────────────────────────
# Helpers
# ────────────────────────────────────────────────

def make_user(username='testuser', password='pass12345', **kwargs):
    user = User.objects.create_user(username=username, password=password, **kwargs)
    return user, password


def make_carrier(user, **kwargs):
    defaults = dict(
        company_name='Test Carrier Co.',
        phone='555-0000',
        address='1 Test St',
        vehicle_type='truck',
        vehicle_capacity_kg=1000,
        license_number='TST-999',
    )
    defaults.update(kwargs)
    return Carrier.objects.create(user=user, **defaults)


def make_shipment(shipper, **kwargs):
    today = datetime.date.today()
    defaults = dict(
        title='Test Shipment',
        cargo_type='general',
        weight_kg=100,
        pickup_address='1 Pickup St',
        pickup_city='PickupCity',
        pickup_date=today + datetime.timedelta(days=1),
        delivery_address='2 Delivery Ave',
        delivery_city='DeliveryCity',
        delivery_deadline=today + datetime.timedelta(days=5),
    )
    defaults.update(kwargs)
    return ShipmentRequest.objects.create(shipper=shipper, **defaults)


# ────────────────────────────────────────────────
# Model Tests
# ────────────────────────────────────────────────

class CarrierModelTest(TestCase):
    def setUp(self):
        self.user, _ = make_user('carrieruser')
        self.carrier = make_carrier(self.user)

    def test_str(self):
        self.assertIn('Test Carrier Co.', str(self.carrier))
        self.assertIn('carrieruser', str(self.carrier))

    def test_absolute_url(self):
        url = self.carrier.get_absolute_url()
        self.assertIn(str(self.carrier.pk), url)

    def test_defaults(self):
        self.assertEqual(self.carrier.rating, 0.00)
        self.assertEqual(self.carrier.total_deliveries, 0)
        self.assertTrue(self.carrier.is_available)


class ShipmentRequestModelTest(TestCase):
    def setUp(self):
        self.user, _ = make_user('shipperuser')
        self.shipment = make_shipment(self.user)

    def test_str(self):
        self.assertIn('Test Shipment', str(self.shipment))
        self.assertIn('PickupCity', str(self.shipment))

    def test_absolute_url(self):
        url = self.shipment.get_absolute_url()
        self.assertIn(str(self.shipment.pk), url)

    def test_default_status(self):
        self.assertEqual(self.shipment.status, 'pending')


class QuoteModelTest(TestCase):
    def setUp(self):
        self.shipper, _ = make_user('quoteshipper')
        self.carrier_user, _ = make_user('quotecarrier')
        self.carrier = make_carrier(self.carrier_user)
        self.shipment = make_shipment(self.shipper)

    def test_create_quote(self):
        quote = Quote.objects.create(
            shipment=self.shipment,
            carrier=self.carrier,
            price=500,
            estimated_days=3,
        )
        self.assertEqual(quote.status, 'pending')
        self.assertIn('Test Carrier Co.', str(quote))

    def test_unique_together(self):
        Quote.objects.create(shipment=self.shipment, carrier=self.carrier, price=500, estimated_days=3)
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            Quote.objects.create(shipment=self.shipment, carrier=self.carrier, price=600, estimated_days=2)


class TrackingModelTest(TestCase):
    def test_tracking_event(self):
        user, _ = make_user('trackuser')
        shipment = make_shipment(user)
        event = Tracking.objects.create(
            shipment=shipment,
            status='In Transit',
            location='Highway 101',
        )
        self.assertIn('In Transit', str(event))
        self.assertIn('Highway 101', str(event))


# ────────────────────────────────────────────────
# View Tests
# ────────────────────────────────────────────────

class AuthViewTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_login_page_loads(self):
        resp = self.client.get(reverse('marketplace:login'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'LogiMarket')

    def test_register_page_loads(self):
        resp = self.client.get(reverse('marketplace:register'))
        self.assertEqual(resp.status_code, 200)

    def test_register_creates_user(self):
        resp = self.client.post(reverse('marketplace:register'), {
            'username': 'newuser',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'new@example.com',
            'password1': 'StrongPass1!',
            'password2': 'StrongPass1!',
        })
        self.assertEqual(User.objects.filter(username='newuser').count(), 1)

    def test_login_redirects_authenticated(self):
        user, pw = make_user('logintest')
        self.client.login(username='logintest', password=pw)
        resp = self.client.get(reverse('marketplace:login'))
        self.assertRedirects(resp, reverse('marketplace:dashboard'))

    def test_logout(self):
        user, pw = make_user('logouttest')
        self.client.login(username='logouttest', password=pw)
        resp = self.client.get(reverse('marketplace:logout'))
        self.assertRedirects(resp, reverse('marketplace:login'))


class DashboardViewTest(TestCase):
    def setUp(self):
        self.user, self.pw = make_user('dashuser')
        self.client = Client()

    def test_dashboard_requires_login(self):
        resp = self.client.get(reverse('marketplace:dashboard'))
        self.assertEqual(resp.status_code, 302)

    def test_dashboard_loads(self):
        self.client.login(username='dashuser', password=self.pw)
        resp = self.client.get(reverse('marketplace:dashboard'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'dashuser')


class ShipmentViewTests(TestCase):
    def setUp(self):
        self.shipper, self.pw = make_user('shipper')
        self.other, _ = make_user('other')
        self.client = Client()
        self.shipment = make_shipment(self.shipper)

    def test_shipment_list_loads(self):
        self.client.login(username='shipper', password=self.pw)
        resp = self.client.get(reverse('marketplace:shipment_list'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Test Shipment')

    def test_shipment_detail_loads(self):
        self.client.login(username='shipper', password=self.pw)
        resp = self.client.get(reverse('marketplace:shipment_detail', kwargs={'pk': self.shipment.pk}))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Test Shipment')

    def test_shipment_create(self):
        today = datetime.date.today()
        self.client.login(username='shipper', password=self.pw)
        resp = self.client.post(reverse('marketplace:shipment_create'), {
            'title': 'New Cargo',
            'cargo_type': 'fragile',
            'weight_kg': '50.00',
            'pickup_address': '10 Pickup Ln',
            'pickup_city': 'CityA',
            'pickup_date': (today + datetime.timedelta(days=1)).isoformat(),
            'delivery_address': '20 Drop Ave',
            'delivery_city': 'CityB',
            'delivery_deadline': (today + datetime.timedelta(days=7)).isoformat(),
        })
        self.assertEqual(ShipmentRequest.objects.filter(title='New Cargo').count(), 1)

    def test_shipment_cancel_by_owner(self):
        self.client.login(username='shipper', password=self.pw)
        resp = self.client.post(reverse('marketplace:shipment_cancel', kwargs={'pk': self.shipment.pk}))
        self.shipment.refresh_from_db()
        self.assertEqual(self.shipment.status, 'cancelled')

    def test_shipment_cancel_rejected_for_non_owner(self):
        self.client.login(username='other', password='pass12345')
        resp = self.client.post(reverse('marketplace:shipment_cancel', kwargs={'pk': self.shipment.pk}))
        self.assertEqual(resp.status_code, 404)


class QuoteViewTests(TestCase):
    def setUp(self):
        self.shipper, self.shipper_pw = make_user('qushipper')
        self.carrier_user, self.carrier_pw = make_user('qucarrier')
        self.carrier = make_carrier(self.carrier_user)
        self.shipment = make_shipment(self.shipper)
        self.client = Client()

    def test_submit_quote(self):
        self.client.login(username='qucarrier', password=self.carrier_pw)
        resp = self.client.post(
            reverse('marketplace:submit_quote', kwargs={'shipment_pk': self.shipment.pk}),
            {'price': '400.00', 'estimated_days': '2', 'notes': 'Fast delivery'},
        )
        self.assertEqual(Quote.objects.filter(shipment=self.shipment, carrier=self.carrier).count(), 1)
        self.shipment.refresh_from_db()
        self.assertEqual(self.shipment.status, 'quoted')

    def test_submit_quote_non_carrier_rejected(self):
        self.client.login(username='qushipper', password=self.shipper_pw)
        resp = self.client.post(
            reverse('marketplace:submit_quote', kwargs={'shipment_pk': self.shipment.pk}),
            {'price': '400.00', 'estimated_days': '2'},
        )
        self.assertEqual(Quote.objects.filter(shipment=self.shipment).count(), 0)

    def test_accept_quote(self):
        quote = Quote.objects.create(
            shipment=self.shipment, carrier=self.carrier, price=400, estimated_days=2
        )
        self.client.login(username='qushipper', password=self.shipper_pw)
        resp = self.client.post(reverse('marketplace:accept_quote', kwargs={'quote_pk': quote.pk}))
        quote.refresh_from_db()
        self.shipment.refresh_from_db()
        self.assertEqual(quote.status, 'accepted')
        self.assertEqual(self.shipment.status, 'accepted')
        self.assertEqual(self.shipment.assigned_carrier, self.carrier)


class CarrierViewTests(TestCase):
    def setUp(self):
        self.user, self.pw = make_user('cviewuser')
        self.carrier_user, self.carrier_pw = make_user('carrierowner')
        self.carrier = make_carrier(self.carrier_user)
        self.client = Client()

    def test_carrier_list_loads(self):
        resp = self.client.get(reverse('marketplace:carrier_list'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Test Carrier Co.')

    def test_carrier_detail_loads(self):
        resp = self.client.get(reverse('marketplace:carrier_detail', kwargs={'pk': self.carrier.pk}))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Test Carrier Co.')

    def test_carrier_register(self):
        self.client.login(username='cviewuser', password=self.pw)
        resp = self.client.post(reverse('marketplace:carrier_register'), {
            'company_name': 'My New Carrier',
            'phone': '555-9999',
            'address': '99 New Rd',
            'vehicle_type': 'van',
            'vehicle_capacity_kg': '500',
            'license_number': 'NEW-555',
            'is_available': True,
        })
        self.assertEqual(Carrier.objects.filter(user=self.user).count(), 1)
