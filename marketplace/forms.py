from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Carrier, ShipmentRequest, Quote, Tracking


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']


class CarrierProfileForm(forms.ModelForm):
    class Meta:
        model = Carrier
        exclude = ['user', 'rating', 'total_deliveries', 'created_at']
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.TextInput(attrs={'class': 'form-control'}),
            'vehicle_type': forms.Select(attrs={'class': 'form-select'}),
            'vehicle_capacity_kg': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'license_number': forms.TextInput(attrs={'class': 'form-control'}),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ShipmentRequestForm(forms.ModelForm):
    class Meta:
        model = ShipmentRequest
        exclude = ['shipper', 'status', 'assigned_carrier', 'created_at', 'updated_at']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'cargo_type': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'weight_kg': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'volume_m3': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.001'}),
            'pickup_address': forms.TextInput(attrs={'class': 'form-control'}),
            'pickup_city': forms.TextInput(attrs={'class': 'form-control'}),
            'pickup_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'delivery_address': forms.TextInput(attrs={'class': 'form-control'}),
            'delivery_city': forms.TextInput(attrs={'class': 'form-control'}),
            'delivery_deadline': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'budget': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }


class QuoteForm(forms.ModelForm):
    class Meta:
        model = Quote
        fields = ['price', 'estimated_days', 'notes']
        widgets = {
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'estimated_days': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class TrackingEventForm(forms.ModelForm):
    class Meta:
        model = Tracking
        fields = ['status', 'location', 'notes']
        widgets = {
            'status': forms.TextInput(attrs={'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


class ShipmentFilterForm(forms.Form):
    STATUS_CHOICES = [('', 'All Statuses')] + ShipmentRequest.STATUS_CHOICES
    CARGO_CHOICES = [('', 'All Types')] + ShipmentRequest.CARGO_CHOICES

    status = forms.ChoiceField(choices=STATUS_CHOICES, required=False,
                               widget=forms.Select(attrs={'class': 'form-select'}))
    cargo_type = forms.ChoiceField(choices=CARGO_CHOICES, required=False,
                                   widget=forms.Select(attrs={'class': 'form-select'}))
    pickup_city = forms.CharField(max_length=100, required=False,
                                  widget=forms.TextInput(attrs={'class': 'form-control',
                                                                'placeholder': 'Pickup city'}))
    delivery_city = forms.CharField(max_length=100, required=False,
                                    widget=forms.TextInput(attrs={'class': 'form-control',
                                                                  'placeholder': 'Delivery city'}))
