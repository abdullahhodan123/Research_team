from django import forms
from .models import ProgrammeApplication


class ProgrammeApplicationForm(forms.ModelForm):
    class Meta:
        model = ProgrammeApplication
        fields = ["name", "email", "phone", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your full name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"placeholder": "01XXXXXXXXX"}),
            "message": forms.Textarea(attrs={"rows": 3, "placeholder": "Your background / why you want to join (optional)"}),
        }
