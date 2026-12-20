
from django import forms
from .models import Enquiry


class EnquiryForm(forms.ModelForm):

    class Meta:
        model = Enquiry
        fields = ["message"]

        widgets = {
            "message": forms.Textarea(attrs={
                "placeholder": "Write your message to the seller...",
                "rows": 5,
                "class": "form-control",
            }),
        }

        labels = {
            "message": "Your message",
        }
