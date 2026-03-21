from django.contrib import admin
from .models import Carrier, ShipmentRequest, Quote, Tracking


@admin.register(Carrier)
class CarrierAdmin(admin.ModelAdmin):
    list_display = ['company_name', 'user', 'vehicle_type', 'rating', 'total_deliveries', 'is_available']
    list_filter = ['vehicle_type', 'is_available']
    search_fields = ['company_name', 'user__username', 'license_number']


@admin.register(ShipmentRequest)
class ShipmentRequestAdmin(admin.ModelAdmin):
    list_display = ['title', 'shipper', 'pickup_city', 'delivery_city', 'status', 'created_at']
    list_filter = ['status', 'cargo_type']
    search_fields = ['title', 'shipper__username', 'pickup_city', 'delivery_city']
    date_hierarchy = 'created_at'


@admin.register(Quote)
class QuoteAdmin(admin.ModelAdmin):
    list_display = ['shipment', 'carrier', 'price', 'estimated_days', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['shipment__title', 'carrier__company_name']


@admin.register(Tracking)
class TrackingAdmin(admin.ModelAdmin):
    list_display = ['shipment', 'status', 'location', 'timestamp']
    list_filter = ['timestamp']
    search_fields = ['shipment__title', 'status', 'location']
