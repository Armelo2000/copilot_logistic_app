from django.urls import path
from . import views

app_name = 'marketplace'

urlpatterns = [
    # Auth
    path('accounts/register/', views.register_view, name='register'),
    path('accounts/login/', views.login_view, name='login'),
    path('accounts/logout/', views.logout_view, name='logout'),

    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Shipments
    path('shipments/', views.shipment_list, name='shipment_list'),
    path('shipments/new/', views.shipment_create, name='shipment_create'),
    path('shipments/<int:pk>/', views.shipment_detail, name='shipment_detail'),
    path('shipments/<int:pk>/edit/', views.shipment_edit, name='shipment_edit'),
    path('shipments/<int:pk>/cancel/', views.shipment_cancel, name='shipment_cancel'),

    # Quotes
    path('shipments/<int:shipment_pk>/quote/', views.submit_quote, name='submit_quote'),
    path('quotes/<int:quote_pk>/accept/', views.accept_quote, name='accept_quote'),

    # Tracking
    path('shipments/<int:shipment_pk>/tracking/', views.add_tracking, name='add_tracking'),

    # Carriers
    path('carriers/', views.carrier_list, name='carrier_list'),
    path('carriers/register/', views.carrier_register, name='carrier_register'),
    path('carriers/edit/', views.carrier_edit, name='carrier_edit'),
    path('carriers/<int:pk>/', views.carrier_detail, name='carrier_detail'),

    # T-FRET landing page
    path('tonfret/', views.tonfret_landing, name='tonfret_landing'),
]
