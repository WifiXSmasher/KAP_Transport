import csv
import os, shutil, datetime
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
from django.conf import settings
from .models import Party, Route, Stop, DeliveryVoucher
from .forms import PartyForm, RouteForm, StopForm, DeliveryVoucherForm, ReportFilterForm


# ── Auth ──────────────────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    error = None
    if request.method == 'POST':
        user = authenticate(request, username=request.POST['username'], password=request.POST['password'])
        if user:
            login(request, user)
            return redirect('dashboard')
        error = "Invalid username or password."
    return render(request, 'transport/login.html', {'error': error})


def logout_view(request):
    logout(request)
    return redirect('login')


# ── Dashboard ─────────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    today = timezone.now().date()
    ctx = {
        'total_vouchers': DeliveryVoucher.objects.count(),
        'this_month': DeliveryVoucher.objects.filter(date__year=today.year, date__month=today.month).count(),
        'total_parties': Party.objects.filter(active=True).count(),
        'total_routes': Route.objects.filter(active=True).count(),
        'recent': DeliveryVoucher.objects.select_related('consigner', 'consignee', 'route', 'from_stop', 'to_stop')[:8],
    }
    return render(request, 'transport/dashboard.html', ctx)


# ── Parties ───────────────────────────────────────────────────────────────────

@login_required
def party_list(request):
    return render(request, 'transport/party_list.html', {'parties': Party.objects.all()})

@login_required
def party_add(request):
    form = PartyForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Party added successfully.")
        return redirect('party_list')
    return render(request, 'transport/party_form.html', {'form': form, 'title': 'Add Party'})

@login_required
def party_edit(request, pk):
    party = get_object_or_404(Party, pk=pk)
    form = PartyForm(request.POST or None, instance=party)
    if form.is_valid():
        form.save()
        messages.success(request, "Party updated.")
        return redirect('party_list')
    return render(request, 'transport/party_form.html', {'form': form, 'title': 'Edit Party', 'obj': party})


# ── Stops ─────────────────────────────────────────────────────────────────────

@login_required
def stop_list(request):
    return render(request, 'transport/stop_list.html', {'stops': Stop.objects.all()})

@login_required
def stop_add(request):
    form = StopForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Stop added successfully.")
        return redirect('stop_list')
    return render(request, 'transport/stop_form.html', {'form': form, 'title': 'Add Stop'})

@login_required
def stop_edit(request, pk):
    stop = get_object_or_404(Stop, pk=pk)
    form = StopForm(request.POST or None, instance=stop)
    if form.is_valid():
        form.save()
        messages.success(request, "Stop updated.")
        return redirect('stop_list')
    return render(request, 'transport/stop_form.html', {'form': form, 'title': 'Edit Stop', 'obj': stop})


# ── Routes ────────────────────────────────────────────────────────────────────

@login_required
def route_list(request):
    routes = Route.objects.select_related('from_stop', 'to_stop').prefetch_related('stops')
    return render(request, 'transport/route_list.html', {'routes': routes})

@login_required
def route_add(request):
    form = RouteForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Route added successfully.")
        return redirect('route_list')
    return render(request, 'transport/route_form.html', {'form': form, 'title': 'Add Route'})

@login_required
def route_edit(request, pk):
    route = get_object_or_404(Route, pk=pk)
    form = RouteForm(request.POST or None, instance=route)
    if form.is_valid():
        form.save()
        messages.success(request, "Route updated.")
        return redirect('route_list')
    return render(request, 'transport/route_form.html', {'form': form, 'title': 'Edit Route', 'obj': route})


# ── Vouchers ──────────────────────────────────────────────────────────────────

def filtered_vouchers(params):
    vouchers = DeliveryVoucher.objects.select_related(
        'consigner', 'consignee', 'route', 'from_stop', 'to_stop', 'booking_clerk'
    )
    q_consigner = params.get('consigner', '')
    q_from_date = params.get('from_date', '')
    q_to_date = params.get('to_date', '')
    q_lr = params.get('lr', '')
    if q_consigner:
        vouchers = vouchers.filter(consigner__name__icontains=q_consigner)
    if q_from_date:
        vouchers = vouchers.filter(date__gte=q_from_date)
    if q_to_date:
        vouchers = vouchers.filter(date__lte=q_to_date)
    if q_lr:
        vouchers = vouchers.filter(lr_no__icontains=q_lr)
    return vouchers, {
        'q_consigner': q_consigner,
        'q_from_date': q_from_date,
        'q_to_date': q_to_date,
        'q_lr': q_lr,
    }

@login_required
def voucher_list(request):
    vouchers, filters = filtered_vouchers(request.GET)
    return render(request, 'transport/voucher_list.html', {
        'vouchers': vouchers[:100],
        **filters,
    })

@login_required
def voucher_download(request):
    vouchers, _ = filtered_vouchers(request.GET)
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="vouchers.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Date', 'LR No', 'Consigner', 'Consignee', 'From', 'To', 'Route',
        'Lorry No', 'Invoice No', 'Boxes', 'Articles', 'Approx Weight Kg',
        'Amount', 'Delivery At', 'To Pay', 'Declared Value', 'Remarks',
    ])
    for voucher in vouchers:
        writer.writerow([
            voucher.date.strftime('%d-%m-%Y'),
            voucher.lr_no,
            voucher.consigner,
            voucher.consignee,
            voucher.from_stop or '',
            voucher.to_stop or '',
            voucher.route,
            voucher.lorry_no,
            voucher.invoice_no,
            voucher.no_of_boxes,
            voucher.no_of_articles or '',
            voucher.approx_weight_kg or '',
            voucher.amount,
            voucher.delivery_at,
            voucher.to_pay or '',
            voucher.declared_value or '',
            voucher.remarks,
        ])
    return response

@login_required
def voucher_add(request):
    form = DeliveryVoucherForm(request.POST or None)
    if form.is_valid():
        v = form.save(commit=False)
        v.booking_clerk = request.user
        v.save()
        messages.success(request, f"Voucher LR-{v.lr_no} created successfully.")
        return redirect('voucher_list')
    return render(request, 'transport/voucher_form.html', {'form': form, 'title': 'New Delivery Voucher'})

@login_required
def voucher_edit(request, pk):
    voucher = get_object_or_404(DeliveryVoucher, pk=pk)
    form = DeliveryVoucherForm(request.POST or None, instance=voucher)
    if form.is_valid():
        form.save()
        messages.success(request, "Voucher updated.")
        return redirect('voucher_list')
    return render(request, 'transport/voucher_form.html', {
        'form': form, 'title': f'Edit Voucher LR-{voucher.lr_no}', 'obj': voucher
    })

@login_required
def voucher_detail(request, pk):
    voucher = get_object_or_404(DeliveryVoucher, pk=pk)
    return render(request, 'transport/voucher_detail.html', {'voucher': voucher})

@login_required
def voucher_bill_download(request, pk):
    voucher = get_object_or_404(
        DeliveryVoucher.objects.select_related(
            'consigner', 'consignee', 'route', 'from_stop', 'to_stop', 'booking_clerk'
        ),
        pk=pk,
    )
    return render(request, 'transport/voucher_bill.html', {'voucher': voucher})


# ── Monthly Report ────────────────────────────────────────────────────────────

@login_required
def monthly_report(request):
    today = timezone.now().date()
    form = ReportFilterForm(request.GET or None, initial={'month': today.month, 'year': today.year})
    vouchers, total_amount, total_boxes, month_label, selected_consigner = [], 0, 0, '', None
    report_requested = False

    if request.GET and form.is_valid():
        report_requested = True
        month = int(form.cleaned_data['month'])
        year = int(form.cleaned_data['year'])
        selected_consigner = form.cleaned_data['consigner']
        qs = DeliveryVoucher.objects.filter(
            date__year=year, date__month=month, consigner=selected_consigner
        ).select_related('consigner', 'consignee', 'route', 'from_stop', 'to_stop', 'booking_clerk').order_by('date', 'lr_no')
        vouchers = qs
        agg = qs.aggregate(ta=Sum('amount'), tb=Sum('no_of_boxes'))
        total_amount = agg['ta'] or 0
        total_boxes = agg['tb'] or 0
        month_label = datetime.date(year, month, 1).strftime('%B %Y')

    return render(request, 'transport/report.html', {
        'form': form, 'vouchers': vouchers,
        'total_amount': total_amount, 'total_boxes': total_boxes,
        'month_label': month_label, 'selected_consigner': selected_consigner,
        'report_requested': report_requested,
    })


# ── Backup ────────────────────────────────────────────────────────────────────

@login_required
def backup_db(request):
    db_path = settings.DATABASES['default']['NAME']
    backup_dir = settings.BASE_DIR / 'backups'
    backup_dir.mkdir(exist_ok=True)
    ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    dest = backup_dir / f'kap_transport_{ts}.db'
    shutil.copy2(db_path, dest)
    messages.success(request, f"Backup saved: backups/kap_transport_{ts}.db")
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))
