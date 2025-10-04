from django import forms
from .models import group,member


class adminform(forms.Form):
    login_input = forms.CharField(
        label="Email or Username",
        max_length=100,
        widget=forms.TextInput(attrs={"placeholder": "Email or Username", "class": "form-control"})
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={"placeholder": "Password", "class": "form-control"})
    )

class groupform(forms.ModelForm):
    class Meta:
        model = group
        fields = ['name', 'platform', 'group_type']


class memberform(forms.ModelForm):
    class Meta:
        model = member
        fields = ['full_name', 'phone_number', 'email', 'username', 'groups']

