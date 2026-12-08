import logging
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.safestring import mark_safe
from django.views.decorators.http import require_POST
from .forms import RegisterForm, LoginForm, NoteForm, PhraseForm
from .models import Note, SecurityPhrase

security_logger = logging.getLogger('notes.security')

def register(request):
    form = RegisterForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        username = form.cleaned_data['username']
        password = form.cleaned_data['password']
        # FLAW 4: A07:2021 - no password strength validation.
        # FIX 4: uncomment this block before creating the user.
        # try:
        #     validate_password(password, User(username=username))
        # except ValidationError as error:
        #     form.add_error('password', error)
        #     return render(request, 'notes/form.html', {'form': form, 'heading': 'Register'})
        User.objects.create_user(username=username, password=password)
        return redirect('login')
    return render(request, 'notes/form.html', {'form': form, 'heading': 'Register'})

def sign_in(request):
    form = LoginForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        user = authenticate(request, **form.cleaned_data)
        if user is not None:
            login(request, user)
            return redirect('home')
        # FLAW 5: A09:2021 - failed authentication has no security event.
        # FIX 5: uncomment the following line (never log the password).
        # security_logger.warning('Authentication failed for username=%r', form.cleaned_data['username'])
        form.add_error(None, 'Invalid username or password.')
    return render(request, 'notes/form.html', {'form': form, 'heading': 'Sign in'})

@require_POST
def sign_out(request):
    logout(request)
    return redirect('login')

@login_required
def home(request):
    notes = Note.objects.filter(owner=request.user).order_by('-created')
    shared_notes = Note.objects.filter(shared=True).exclude(owner=request.user).order_by('-created')
    return render(request, 'notes/home.html', {'notes': notes, 'shared_notes': shared_notes})

@login_required
def create_note(request):
    form = NoteForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        note = Note.objects.create(owner=request.user, **form.cleaned_data)
        return redirect('detail', pk=note.pk)
    return render(request, 'notes/form.html', {'form': form, 'heading': 'New note'})

@login_required
def detail(request, pk):
    # FLAW 1: A01:2021 - missing object-level authorization.
    note = get_object_or_404(Note, pk=pk)
    # FIX 1: comment out the line above and uncomment the next line.
    # note = get_object_or_404(Note, Q(owner=request.user) | Q(shared=True), pk=pk)

    # FLAW 3: A03:2021 - user-supplied content is marked as trusted HTML.
    body = mark_safe(note.body)
    # FIX 3: comment out the line above and uncomment the next line.
    # body = note.body
    return render(request, 'notes/detail.html', {'note': note, 'body': body})

@login_required
def set_phrase(request):
    form = PhraseForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        phrase = form.cleaned_data['phrase']
        # FLAW 2: A02:2021 - confidential verification phrase stored as plaintext.
        stored_value = phrase
        # FIX 2a: comment out the line above and uncomment the next line.
        # stored_value = make_password(phrase)
        SecurityPhrase.objects.update_or_create(owner=request.user,
                                                defaults={'value': stored_value})
        return render(request, 'notes/status.html', {'heading': 'Security phrase', 'message': 'Phrase saved.'})
    return render(request, 'notes/form.html', {'form': form, 'heading': 'Set security phrase'})

@login_required
def verify_phrase(request):
    form = PhraseForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        record = SecurityPhrase.objects.filter(owner=request.user).first()
        phrase = form.cleaned_data['phrase']
        # FLAW 2 continued: verification uses the plaintext value.
        valid = record is not None and record.value == phrase
        # FIX 2b: comment out the line above and uncomment the next line.
        # valid = record is not None and check_password(phrase, record.value)
        message = 'Phrase verified.' if valid else 'Phrase not verified.'
        return render(request, 'notes/status.html', {'heading': 'Verify security phrase', 'message': message})
    return render(request, 'notes/form.html', {'form': form, 'heading': 'Verify security phrase'})
