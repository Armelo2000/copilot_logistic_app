from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.db.models import Q, Count, Avg
from django.utils import timezone

from .models import Carrier, ShipmentRequest, Quote, Tracking
from .forms import (
    UserRegistrationForm, CarrierProfileForm, ShipmentRequestForm,
    QuoteForm, TrackingEventForm, ShipmentFilterForm,
)


# ────────────────────────────────────────────────
# Auth views
# ────────────────────────────────────────────────

def register_view(request):
    if request.user.is_authenticated:
        return redirect('marketplace:dashboard')
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your account has been created.')
            return redirect('marketplace:dashboard')
    else:
        form = UserRegistrationForm()
    return render(request, 'marketplace/auth/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('marketplace:dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, f'Welcome back, {form.get_user().first_name or form.get_user().username}!')
            return redirect(request.GET.get('next', 'marketplace:dashboard'))
    else:
        form = AuthenticationForm()
    return render(request, 'marketplace/auth/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('marketplace:login')


# ────────────────────────────────────────────────
# Dashboard
# ────────────────────────────────────────────────

@login_required
def dashboard(request):
    user = request.user
    is_carrier = hasattr(user, 'carrier_profile')

    recent_shipments = ShipmentRequest.objects.select_related('shipper', 'assigned_carrier')
    my_shipments = ShipmentRequest.objects.filter(shipper=user).order_by('-created_at')[:5]

    stats = {
        'total_shipments': ShipmentRequest.objects.count(),
        'pending': ShipmentRequest.objects.filter(status='pending').count(),
        'in_transit': ShipmentRequest.objects.filter(status='in_transit').count(),
        'delivered': ShipmentRequest.objects.filter(status='delivered').count(),
        'total_carriers': Carrier.objects.filter(is_available=True).count(),
    }

    carrier_quotes = []
    if is_carrier:
        carrier_quotes = Quote.objects.filter(
            carrier=user.carrier_profile, status='pending'
        ).select_related('shipment').order_by('-created_at')[:5]

    context = {
        'is_carrier': is_carrier,
        'stats': stats,
        'my_shipments': my_shipments,
        'recent_shipments': recent_shipments.order_by('-created_at')[:6],
        'carrier_quotes': carrier_quotes,
    }
    return render(request, 'marketplace/dashboard.html', context)


# ────────────────────────────────────────────────
# Shipment views
# ────────────────────────────────────────────────

@login_required
def shipment_list(request):
    shipments = ShipmentRequest.objects.select_related('shipper', 'assigned_carrier')
    filter_form = ShipmentFilterForm(request.GET)

    if filter_form.is_valid():
        if filter_form.cleaned_data['status']:
            shipments = shipments.filter(status=filter_form.cleaned_data['status'])
        if filter_form.cleaned_data['cargo_type']:
            shipments = shipments.filter(cargo_type=filter_form.cleaned_data['cargo_type'])
        if filter_form.cleaned_data['pickup_city']:
            shipments = shipments.filter(
                pickup_city__icontains=filter_form.cleaned_data['pickup_city']
            )
        if filter_form.cleaned_data['delivery_city']:
            shipments = shipments.filter(
                delivery_city__icontains=filter_form.cleaned_data['delivery_city']
            )

    return render(request, 'marketplace/shipments/list.html', {
        'shipments': shipments,
        'filter_form': filter_form,
    })


@login_required
def shipment_detail(request, pk):
    shipment = get_object_or_404(ShipmentRequest, pk=pk)
    quotes = shipment.quotes.select_related('carrier').all()
    tracking_events = shipment.tracking_events.all()

    is_owner = shipment.shipper == request.user
    is_carrier = hasattr(request.user, 'carrier_profile')
    already_quoted = is_carrier and quotes.filter(carrier=request.user.carrier_profile).exists()
    user_quote = quotes.filter(carrier=request.user.carrier_profile).first() if is_carrier else None

    quote_form = QuoteForm()
    tracking_form = TrackingEventForm()

    return render(request, 'marketplace/shipments/detail.html', {
        'shipment': shipment,
        'quotes': quotes,
        'tracking_events': tracking_events,
        'is_owner': is_owner,
        'is_carrier': is_carrier,
        'already_quoted': already_quoted,
        'user_quote': user_quote,
        'quote_form': quote_form,
        'tracking_form': tracking_form,
    })


@login_required
def shipment_create(request):
    if request.method == 'POST':
        form = ShipmentRequestForm(request.POST)
        if form.is_valid():
            shipment = form.save(commit=False)
            shipment.shipper = request.user
            shipment.save()
            messages.success(request, 'Shipment request created successfully!')
            return redirect('marketplace:shipment_detail', pk=shipment.pk)
    else:
        form = ShipmentRequestForm()
    return render(request, 'marketplace/shipments/form.html', {'form': form, 'action': 'Create'})


@login_required
def shipment_edit(request, pk):
    shipment = get_object_or_404(ShipmentRequest, pk=pk, shipper=request.user)
    if shipment.status not in ('pending', 'quoted'):
        messages.warning(request, 'This shipment cannot be edited in its current state.')
        return redirect('marketplace:shipment_detail', pk=pk)
    if request.method == 'POST':
        form = ShipmentRequestForm(request.POST, instance=shipment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Shipment updated successfully.')
            return redirect('marketplace:shipment_detail', pk=shipment.pk)
    else:
        form = ShipmentRequestForm(instance=shipment)
    return render(request, 'marketplace/shipments/form.html', {
        'form': form, 'shipment': shipment, 'action': 'Edit'
    })


@login_required
def shipment_cancel(request, pk):
    shipment = get_object_or_404(ShipmentRequest, pk=pk, shipper=request.user)
    if request.method == 'POST':
        shipment.status = 'cancelled'
        shipment.save()
        messages.info(request, 'Shipment has been cancelled.')
        return redirect('marketplace:shipment_detail', pk=pk)
    return render(request, 'marketplace/shipments/confirm_cancel.html', {'shipment': shipment})


# ────────────────────────────────────────────────
# Quote views
# ────────────────────────────────────────────────

@login_required
def submit_quote(request, shipment_pk):
    shipment = get_object_or_404(ShipmentRequest, pk=shipment_pk)
    if not hasattr(request.user, 'carrier_profile'):
        messages.error(request, 'Only carriers can submit quotes.')
        return redirect('marketplace:shipment_detail', pk=shipment_pk)
    carrier = request.user.carrier_profile
    if Quote.objects.filter(shipment=shipment, carrier=carrier).exists():
        messages.warning(request, 'You have already submitted a quote for this shipment.')
        return redirect('marketplace:shipment_detail', pk=shipment_pk)
    if request.method == 'POST':
        form = QuoteForm(request.POST)
        if form.is_valid():
            quote = form.save(commit=False)
            quote.shipment = shipment
            quote.carrier = carrier
            quote.save()
            if shipment.status == 'pending':
                shipment.status = 'quoted'
                shipment.save()
            messages.success(request, 'Quote submitted successfully!')
            return redirect('marketplace:shipment_detail', pk=shipment_pk)
    return redirect('marketplace:shipment_detail', pk=shipment_pk)


@login_required
def accept_quote(request, quote_pk):
    quote = get_object_or_404(Quote, pk=quote_pk)
    shipment = quote.shipment
    if shipment.shipper != request.user:
        messages.error(request, 'You are not authorized to accept quotes for this shipment.')
        return redirect('marketplace:shipment_detail', pk=shipment.pk)
    if request.method == 'POST':
        # Reject all other quotes
        shipment.quotes.exclude(pk=quote_pk).update(status='rejected')
        quote.status = 'accepted'
        quote.save()
        shipment.status = 'accepted'
        shipment.assigned_carrier = quote.carrier
        shipment.save()
        # Add initial tracking event
        Tracking.objects.create(
            shipment=shipment,
            status='Carrier Assigned',
            location=shipment.pickup_city,
            notes=f'Carrier {quote.carrier.company_name} has been assigned.',
        )
        messages.success(request, f'Quote from {quote.carrier.company_name} accepted!')
        return redirect('marketplace:shipment_detail', pk=shipment.pk)
    return redirect('marketplace:shipment_detail', pk=shipment.pk)


# ────────────────────────────────────────────────
# Tracking views
# ────────────────────────────────────────────────

@login_required
def add_tracking(request, shipment_pk):
    shipment = get_object_or_404(ShipmentRequest, pk=shipment_pk)
    is_assigned_carrier = (
        hasattr(request.user, 'carrier_profile') and
        shipment.assigned_carrier == request.user.carrier_profile
    )
    is_owner = shipment.shipper == request.user
    if not (is_assigned_carrier or is_owner):
        messages.error(request, 'You are not authorized to add tracking events.')
        return redirect('marketplace:shipment_detail', pk=shipment_pk)
    if request.method == 'POST':
        form = TrackingEventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.shipment = shipment
            event.save()
            # Auto-update shipment status if applicable
            status_lower = event.status.lower()
            if 'transit' in status_lower or 'picked up' in status_lower:
                shipment.status = 'in_transit'
                shipment.save()
            elif 'delivered' in status_lower:
                shipment.status = 'delivered'
                shipment.save()
                if shipment.assigned_carrier:
                    shipment.assigned_carrier.total_deliveries += 1
                    shipment.assigned_carrier.save()
            messages.success(request, 'Tracking event added.')
            return redirect('marketplace:shipment_detail', pk=shipment_pk)
    return redirect('marketplace:shipment_detail', pk=shipment_pk)


# ────────────────────────────────────────────────
# Carrier views
# ────────────────────────────────────────────────

def carrier_list(request):
    carriers = Carrier.objects.select_related('user').filter(is_available=True).order_by('-rating')
    vehicle_filter = request.GET.get('vehicle_type', '')
    if vehicle_filter:
        carriers = carriers.filter(vehicle_type=vehicle_filter)
    return render(request, 'marketplace/carriers/list.html', {
        'carriers': carriers,
        'vehicle_filter': vehicle_filter,
        'vehicle_choices': Carrier.VEHICLE_CHOICES,
    })


def carrier_detail(request, pk):
    carrier = get_object_or_404(Carrier, pk=pk)
    completed_shipments = carrier.assigned_shipments.filter(status='delivered').order_by('-updated_at')[:5]
    return render(request, 'marketplace/carriers/detail.html', {
        'carrier': carrier,
        'completed_shipments': completed_shipments,
    })


@login_required
def carrier_register(request):
    if hasattr(request.user, 'carrier_profile'):
        messages.info(request, 'You already have a carrier profile.')
        return redirect('marketplace:carrier_detail', pk=request.user.carrier_profile.pk)
    if request.method == 'POST':
        form = CarrierProfileForm(request.POST)
        if form.is_valid():
            carrier = form.save(commit=False)
            carrier.user = request.user
            carrier.save()
            messages.success(request, 'Carrier profile created!')
            return redirect('marketplace:carrier_detail', pk=carrier.pk)
    else:
        form = CarrierProfileForm()
    return render(request, 'marketplace/carriers/register.html', {'form': form})


@login_required
def carrier_edit(request):
    carrier = get_object_or_404(Carrier, user=request.user)
    if request.method == 'POST':
        form = CarrierProfileForm(request.POST, instance=carrier)
        if form.is_valid():
            form.save()
            messages.success(request, 'Carrier profile updated.')
            return redirect('marketplace:carrier_detail', pk=carrier.pk)
    else:
        form = CarrierProfileForm(instance=carrier)
    return render(request, 'marketplace/carriers/register.html', {
        'form': form, 'editing': True, 'carrier': carrier
    })


# ────────────────────────────────────────────────
# T-FRET landing page
# ────────────────────────────────────────────────

def tonfret_landing(request):
    """Public landing page for the T-FRET logistics brand."""
    return render(request, 'marketplace/tonfret_landing.html')
