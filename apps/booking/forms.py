from django import forms

from .models import Bay, Service


class SlotForm(forms.Form):
    service = forms.ModelChoiceField(Service.objects.filter(is_active=True), label="Услуга")
    bay = forms.ModelChoiceField(Bay.objects.filter(is_active=True), label="Пост")
    date = forms.DateField(label="Дата", widget=forms.DateInput(attrs={"type": "date"}))


class BookingForm(forms.Form):
    car = forms.ModelChoiceField(queryset=None, label="Автомобиль")
    service = forms.ModelChoiceField(Service.objects.filter(is_active=True))
    bay = forms.ModelChoiceField(Bay.objects.filter(is_active=True))
    start = forms.DateTimeField()
    complaint = forms.CharField(label="Что беспокоит", required=False, max_length=1000, widget=forms.Textarea(attrs={"rows": 3}))

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["car"].queryset = user.cars.all()