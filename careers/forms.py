from django import forms
from .models import JobApplication


class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = ["name", "email", "phone", "cover_note"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your full name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"placeholder": "01XXXXXXXXX"}),
            "cover_note": forms.Textarea(attrs={"rows": 4, "placeholder": "A short cover note — your background and why this role (optional)"}),
        }
