
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

from .models import VendorApplication

User = get_user_model()


class RegistrationForm(UserCreationForm):

    email = forms.EmailField(required=True)

    phone_number = forms.CharField(
        max_length=20,
        required=False
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "phone_number",
            "password1",
            "password2",
        ]


class VendorApplicationForm(forms.ModelForm):

    class Meta:
        model = VendorApplication
        fields = [
            "application_type",
            "organization_name",
            "description",
        ]

        widgets = {
            "application_type": forms.Select(
                attrs={"class": "form-control"}
            ),
            "organization_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Business or organization name (optional)"
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 5,
                    "placeholder": "Describe what you intend to sell or the services you will offer."
                }
            ),
        }

    def clean(self):
        cleaned_data = super().clean()

        application_type = cleaned_data.get("application_type")
        organization_name = cleaned_data.get("organization_name")

        if (
            application_type == VendorApplication.ApplicationType.BUSINESS
            and not organization_name
        ):
            self.add_error(
                "organization_name",
                "Please provide your business or organization name."
            )

        return cleaned_data
