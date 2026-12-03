from django import forms
from .models import EnrollmentRequest


class EnrollmentRequestForm(forms.ModelForm):
    """No-login enrollment request: name, email, phone, optional note.
    The course is fixed to the course detail page the form sits on."""

    class Meta:
        model = EnrollmentRequest
        fields = ["name", "email", "phone", "note"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your full name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"placeholder": "01XXXXXXXXX"}),
            "note": forms.Textarea(attrs={"rows": 3, "placeholder": "Anything the team should know (optional)"}),
        }
