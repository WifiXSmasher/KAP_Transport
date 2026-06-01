from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    # Parties
    path('parties/', views.party_list, name='party_list'),
    path('parties/add/', views.party_add, name='party_add'),
    path('parties/<int:pk>/edit/', views.party_edit, name='party_edit'),
    # Stops
    path('stops/', views.stop_list, name='stop_list'),
    path('stops/add/', views.stop_add, name='stop_add'),
    path('stops/<int:pk>/edit/', views.stop_edit, name='stop_edit'),
    # Routes
    path('routes/', views.route_list, name='route_list'),
    path('routes/add/', views.route_add, name='route_add'),
    path('routes/<int:pk>/edit/', views.route_edit, name='route_edit'),
    # Vouchers
    path('vouchers/', views.voucher_list, name='voucher_list'),
    path('vouchers/download/', views.voucher_download, name='voucher_download'),
    path('vouchers/add/', views.voucher_add, name='voucher_add'),
    path('vouchers/<int:pk>/download/', views.voucher_bill_download, name='voucher_bill_download'),
    path('vouchers/<int:pk>/', views.voucher_detail, name='voucher_detail'),
    path('vouchers/<int:pk>/edit/', views.voucher_edit, name='voucher_edit'),
    # Report & Backup
    path('report/', views.monthly_report, name='monthly_report'),
    path('backup/', views.backup_db, name='backup_db'),
]
