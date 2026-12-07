from django import forms
from .models import (
    login_table, State, City, Area, Vehicle, Booking,
    Complaint, Feedback, Contactus, ChatMessage
)

class BootstrapModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({'class': 'form-check-input'})
            elif isinstance(field.widget, forms.FileInput):
                field.widget.attrs.update({'class': 'form-control-file'})
            else:
                existing_class = field.widget.attrs.get('class', '')
                field.widget.attrs.update({'class': f'{existing_class} form-control'.strip()})


class LoginTableAdminForm(BootstrapModelForm):
    dob = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        required=False
    )
    password = forms.CharField(
        widget=forms.PasswordInput(render_value=True, attrs={'class': 'form-control'}),
        required=False
    )

    class Meta:
        model = login_table
        fields = ['name', 'email_id', 'phone_no', 'password', 'photo', 'license', 'adhar_card', 'dob', 'address', 'usertype', 'is_verified', 'comments']
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
        }


class StateAdminForm(BootstrapModelForm):
    class Meta:
        model = State
        fields = ['name']


class CityAdminForm(BootstrapModelForm):
    class Meta:
        model = City
        fields = ['name', 'state']


class AreaAdminForm(BootstrapModelForm):
    class Meta:
        model = Area
        fields = ['name', 'city']


class VehicleAdminForm(BootstrapModelForm):
    class Meta:
        model = Vehicle
        fields = [
            'vendor', 'company', 'model_name', 'model_year', 'rent_perday',
            'location', 'state', 'city', 'area', 'model_photo', 'rc_book'
        ]


class BookingAdminForm(BootstrapModelForm):
    booking_from = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
        required=True
    )
    booking_to = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
        required=True
    )

    class Meta:
        model = Booking
        fields = [
            'user', 'vehicle', 'booking_from', 'booking_to', 'booking_amount',
            'payment_mode', 'payment_status', 'is_confirmed', 'cancellation_status'
        ]


class ComplaintAdminForm(BootstrapModelForm):
    class Meta:
        model = Complaint
        fields = ['user', 'vehicle', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }


class FeedbackAdminForm(BootstrapModelForm):
    RATING_CHOICES = [(i, f'{i} Stars') for i in range(1, 6)]
    rating = forms.ChoiceField(choices=RATING_CHOICES, widget=forms.Select(attrs={'class': 'form-control'}))

    class Meta:
        model = Feedback
        fields = ['user', 'vehicle', 'rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 4}),
        }


class ContactusAdminForm(BootstrapModelForm):
    class Meta:
        model = Contactus
        fields = ['name', 'email', 'subject', 'message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4}),
        }


class ChatMessageAdminForm(BootstrapModelForm):
    class Meta:
        model = ChatMessage
        fields = ['user', 'message', 'response']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 3}),
            'response': forms.Textarea(attrs={'rows': 4}),
        }
