from django.contrib import admin
from .models import Party, Route, Stop, DeliveryVoucher

@admin.register(Party)
class PartyAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'phone', 'active']
    list_filter = ['active']
    search_fields = ['name', 'city']

@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ['name', 'from_stop', 'to_stop', 'locations_display', 'active']
    list_filter = ['active', 'from_stop', 'to_stop']
    filter_horizontal = ['stops']

@admin.register(Stop)
class StopAdmin(admin.ModelAdmin):
    list_display = ['name', 'active']
    list_filter = ['active']
    search_fields = ['name']

@admin.register(DeliveryVoucher)
class VoucherAdmin(admin.ModelAdmin):
    list_display = ['lr_no', 'date', 'consigner', 'consignee', 'lorry_no', 'invoice_no', 'no_of_boxes', 'amount']
    list_filter = ['date', 'route']
    search_fields = ['lr_no', 'invoice_no', 'lorry_no']
    readonly_fields = ['lr_no', 'booking_clerk']
