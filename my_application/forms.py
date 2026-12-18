
from django import forms
from django.contrib.auth.models import User
from .models import FollowUp


class FollowUpForm(forms.ModelForm):

    class Meta:
        model = FollowUp
        fields = ['follow_up_date', 'notes']

        widgets = {
            'follow_up_date': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'form-control'
            }),

            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter follow-up notes'
            }),
        }


class ProfileForm(forms.ModelForm):

    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email'
        ]

        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control'
            }),

            'first_name': forms.TextInput(attrs={
                'class': 'form-control'
            }),

            'last_name': forms.TextInput(attrs={
                'class': 'form-control'
            }),

            'email': forms.EmailInput(attrs={
                'class': 'form-control'
            }),
        }
