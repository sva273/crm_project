from django import forms
from .models import Client, Deal, Task, Activity
from django.contrib.auth.models import User


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['name', 'company', 'email', 'phone', 'source', 'status', 'manager']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'data-validate': 'required|minLength:2'
            }),
            'company': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'data-validate': 'email'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'data-validate': 'phone'
            }),
            'source': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'manager': forms.Select(attrs={'class': 'form-control'}),
        }


class DealForm(forms.ModelForm):
    class Meta:
        model = Deal
        fields = ['title', 'client', 'amount', 'stage', 'close_date', 'manager']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'data-validate': 'required|minLength:3'
            }),
            'client': forms.Select(attrs={
                'class': 'form-control',
                'data-validate': 'required'
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'data-validate': 'required|positive'
            }),
            'stage': forms.Select(attrs={'class': 'form-control'}),
            'close_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'data-validate': 'date'
            }),
            'manager': forms.Select(attrs={'class': 'form-control'}),
        }


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'due_date', 'comments', 'assigned_to', 'client', 'deal', 'completed']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'data-validate': 'required|minLength:3'
            }),
            'due_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'data-validate': 'required|date|futureDate'
            }),
            'comments': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'assigned_to': forms.Select(attrs={
                'class': 'form-control',
                'data-validate': 'required'
            }),
            'client': forms.Select(attrs={'class': 'form-control'}),
            'deal': forms.Select(attrs={'class': 'form-control'}),
            'completed': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ActivityForm(forms.ModelForm):
    class Meta:
        model = Activity
        fields = ['activity_type', 'action', 'notes', 'client', 'deal']
        widgets = {
            'activity_type': forms.Select(attrs={
                'class': 'form-control',
                'data-validate': 'required'
            }),
            'action': forms.TextInput(attrs={
                'class': 'form-control',
                'data-validate': 'required|minLength:3'
            }),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'client': forms.Select(attrs={'class': 'form-control'}),
            'deal': forms.Select(attrs={'class': 'form-control'}),
        }


class ClientFilterForm(forms.Form):
    manager = forms.ModelChoiceField(
        queryset=User.objects.all(),
        required=False,
        empty_label="All Managers",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    status = forms.ChoiceField(
        choices=[('', 'All Statuses')] + Client._meta.get_field('status').choices,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    source = forms.ChoiceField(
        choices=[('', 'All Sources')] + Client._meta.get_field('source').choices,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Search...'})
    )


