from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class Carrier(models.Model):
    VEHICLE_CHOICES = [
        ('truck', 'Truck'),
        ('van', 'Van'),
        ('motorcycle', 'Motorcycle'),
        ('ship', 'Ship'),
        ('plane', 'Plane'),
        ('train', 'Train'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='carrier_profile')
    company_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=30)
    address = models.CharField(max_length=300)
    vehicle_type = models.CharField(max_length=50, choices=VEHICLE_CHOICES)
    vehicle_capacity_kg = models.DecimalField(max_digits=10, decimal_places=2)
    license_number = models.CharField(max_length=100)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    total_deliveries = models.PositiveIntegerField(default=0)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.company_name} ({self.user.username})"

    def get_absolute_url(self):
        return reverse('marketplace:carrier_detail', kwargs={'pk': self.pk})


class ShipmentRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('quoted', 'Quoted'),
        ('accepted', 'Accepted'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    CARGO_CHOICES = [
        ('general', 'General Cargo'),
        ('fragile', 'Fragile'),
        ('perishable', 'Perishable'),
        ('hazardous', 'Hazardous'),
        ('oversized', 'Oversized'),
        ('electronics', 'Electronics'),
        ('furniture', 'Furniture'),
        ('documents', 'Documents'),
    ]

    shipper = models.ForeignKey(User, on_delete=models.CASCADE, related_name='shipment_requests')
    title = models.CharField(max_length=200)
    cargo_type = models.CharField(max_length=50, choices=CARGO_CHOICES)
    description = models.TextField(blank=True)
    weight_kg = models.DecimalField(max_digits=10, decimal_places=2)
    volume_m3 = models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True)
    pickup_address = models.CharField(max_length=300)
    pickup_city = models.CharField(max_length=100)
    pickup_date = models.DateField()
    delivery_address = models.CharField(max_length=300)
    delivery_city = models.CharField(max_length=100)
    delivery_deadline = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    budget = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    assigned_carrier = models.ForeignKey(
        Carrier, null=True, blank=True, on_delete=models.SET_NULL, related_name='assigned_shipments'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.pickup_city} → {self.delivery_city})"

    def get_absolute_url(self):
        return reverse('marketplace:shipment_detail', kwargs={'pk': self.pk})


class Quote(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('withdrawn', 'Withdrawn'),
    ]

    shipment = models.ForeignKey(ShipmentRequest, on_delete=models.CASCADE, related_name='quotes')
    carrier = models.ForeignKey(Carrier, on_delete=models.CASCADE, related_name='quotes')
    price = models.DecimalField(max_digits=12, decimal_places=2)
    estimated_days = models.PositiveIntegerField()
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('shipment', 'carrier')
        ordering = ['price']

    def __str__(self):
        return f"Quote by {self.carrier.company_name} for {self.shipment.title} – ${self.price}"


class Tracking(models.Model):
    shipment = models.ForeignKey(ShipmentRequest, on_delete=models.CASCADE, related_name='tracking_events')
    status = models.CharField(max_length=100)
    location = models.CharField(max_length=300)
    notes = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.shipment.title} – {self.status} at {self.location}"
