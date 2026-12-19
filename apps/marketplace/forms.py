
from django import forms
from .models import Listing


class ListingForm(forms.ModelForm):

    class Meta:
        model = Listing
        fields = [
            "listing_type",
            "title",
            "category",
            "description",
            "price",
            "image",
            "location",
            "status",
        ]

        widgets = {
            "listing_type": forms.Select(attrs={
                "class": "form-control",
            }),
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. Quality Laptop",
            }),
            "category": forms.Select(attrs={
                "class": "form-control",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Describe what you are selling...",
                "rows": 5,
            }),
            "price": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Enter price in KSh",
                "min": "0",
                "step": "0.01",
            }),
            "image": forms.ClearableFileInput(attrs={
                "class": "form-control",
                "accept": "image/*",
            }),
            "location": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. Kisii University",
            }),
            "status": forms.Select(attrs={
                "class": "form-control",
            }),
        }
