from django import forms
from django.db.models import Q
from .models import Party, Route, Stop, DeliveryVoucher


class PartyForm(forms.ModelForm):
    class Meta:
        model = Party
        fields = ['name', 'city', 'phone', 'address', 'gst_no', 'active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'gst_no': forms.TextInput(attrs={'class': 'form-control'}),
            'active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class StopForm(forms.ModelForm):
    class Meta:
        model = Stop
        fields = ['name', 'active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class RouteForm(forms.ModelForm):
    class Meta:
        model = Route
        fields = ['name', 'from_stop', 'to_stop', 'stops', 'active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'from_stop': forms.Select(attrs={'class': 'form-select'}),
            'to_stop': forms.Select(attrs={'class': 'form-select'}),
            'stops': forms.CheckboxSelectMultiple(),
            'active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        route_stop_ids = []
        if self.instance and self.instance.pk:
            route_stop_ids = list(self.instance.stops.values_list('pk', flat=True))
            route_stop_ids.extend([self.instance.from_stop_id, self.instance.to_stop_id])
        stops = Stop.objects.filter(Q(active=True) | Q(pk__in=route_stop_ids)).distinct()
        self.fields['from_stop'].queryset = stops
        self.fields['to_stop'].queryset = stops
        self.fields['stops'].queryset = stops
        self.fields['from_stop'].required = True
        self.fields['to_stop'].required = True
        self.fields['stops'].required = False
        self.fields['from_stop'].empty_label = "Select from location"
        self.fields['to_stop'].empty_label = "Select to location"
        self.fields['stops'].help_text = "Tick every stop covered by this route. From and To will be included automatically."

    def clean(self):
        cleaned_data = super().clean()
        from_stop = cleaned_data.get('from_stop')
        to_stop = cleaned_data.get('to_stop')
        if from_stop and to_stop and from_stop == to_stop:
            raise forms.ValidationError("From and To locations must be different stops.")
        selected_stops = list(cleaned_data.get('stops') or [])
        for stop in [from_stop, to_stop]:
            if stop and stop not in selected_stops:
                selected_stops.append(stop)
        cleaned_data['stops'] = selected_stops
        return cleaned_data


class DeliveryVoucherForm(forms.ModelForm):
    class Meta:
        model = DeliveryVoucher
        exclude = ['lr_no', 'booking_clerk', 'created_at', 'updated_at']
        widgets = {
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'consigner': forms.Select(attrs={'class': 'form-select'}),
            'consignee': forms.Select(attrs={'class': 'form-select'}),
            'from_stop': forms.Select(attrs={'class': 'form-select'}),
            'to_stop': forms.Select(attrs={'class': 'form-select'}),
            'route': forms.Select(attrs={'class': 'form-select'}),
            'lorry_no': forms.TextInput(attrs={'class': 'form-control'}),
            'invoice_no': forms.TextInput(attrs={'class': 'form-control'}),
            'no_of_boxes': forms.NumberInput(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'delivery_at': forms.TextInput(attrs={'class': 'form-control'}),
            'no_of_articles': forms.NumberInput(attrs={'class': 'form-control'}),
            'approx_weight_kg': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'service_tax': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'to_pay': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'declared_value': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['consigner'].queryset = Party.objects.filter(active=True)
        self.fields['consignee'].queryset = Party.objects.filter(active=True)
        self.fields['from_stop'].queryset = Stop.objects.filter(active=True)
        self.fields['to_stop'].queryset = Stop.objects.filter(active=True)
        self.fields['route'].queryset = Route.objects.filter(active=True)
        self.fields['from_stop'].required = False
        self.fields['to_stop'].required = False
        for f in ['delivery_at', 'no_of_articles', 'approx_weight_kg',
                  'service_tax', 'to_pay', 'declared_value', 'remarks']:
            self.fields[f].required = False


class ReportFilterForm(forms.Form):
    MONTH_CHOICES = [
        (1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'),
        (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'),
        (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December'),
    ]
    month = forms.ChoiceField(choices=MONTH_CHOICES, widget=forms.Select(attrs={'class': 'form-select'}))
    year = forms.IntegerField(widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '2020', 'max': '2099'}))
    consigner = forms.ModelChoiceField(
        queryset=Party.objects.all(),
        required=True,
        empty_label="Select Consigner",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
