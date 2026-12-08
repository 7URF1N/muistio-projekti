from django import forms
from django.contrib.auth.models import User

class RegisterForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(max_length=128, widget=forms.PasswordInput)

    def clean_username(self):
        username = self.cleaned_data['username']
        User._meta.get_field('username').run_validators(username)
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('Username already exists.')
        return username

class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(max_length=128, widget=forms.PasswordInput)

class NoteForm(forms.Form):
    title = forms.CharField(max_length=100)
    body = forms.CharField(max_length=5000, widget=forms.Textarea)
    shared = forms.BooleanField(required=False, label="Share with signed-in users")

class PhraseForm(forms.Form):
    phrase = forms.CharField(min_length=12, max_length=128, strip=False,
                             widget=forms.PasswordInput)
