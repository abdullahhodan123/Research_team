from django import forms
from .models import ToolRequest


class ToolRequestForm(forms.ModelForm):
    class Meta:
        model = ToolRequest
        fields = ["name", "email", "phone", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your full name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"placeholder": "01XXXXXXXXX (optional)"}),
            "message": forms.Textarea(attrs={"rows": 3, "placeholder": "What do you plan to use this tool for? (optional)"}),
        }
