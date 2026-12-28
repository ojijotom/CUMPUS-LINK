
from django import forms

from .models import ServiceProfile


class ServiceProfileForm(forms.ModelForm):

    class Meta:
        model = ServiceProfile

        fields = [
            "skills",
            "experience_years",
            "availability",
            "additional_information",
        ]

        widgets = {
            "skills": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Describe your skills and expertise...",
                "rows": 4,
            }),

            "experience_years": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 0,
                "placeholder": "Years of experience",
            }),

            "availability": forms.Select(attrs={
                "class": "form-control",
            }),

            "additional_information": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Add qualifications, working hours or other details...",
                "rows": 4,
            }),
        }
