
#################################################################
#
#   Forms used for rendering html
#
#################################################################

import re
from django import forms
from .models import *
from django.core.exceptions import ValidationError


# Image Handling
from PIL import Image
from django.core.files import File
from django.core.files.images import ImageFile

# utils/validators.py (or forms.py if you prefer)
def validate_password_strength(password):
    if len(password) < 8:
        raise ValidationError("Password must be at least 8 characters long.")
    if not re.search(r'[A-Z]', password):
        raise ValidationError("Password must contain at least one uppercase letter.")
    if not re.search(r'[a-z]', password):
        raise ValidationError("Password must contain at least one lowercase letter.")
    if not re.search(r'\d', password):
        raise ValidationError("Password must contain at least one number.")
    #if not re.search(r'[^\w\s]', password):  # special character
    #    raise ValidationError("Password must contain at least one special character.")

    
def is_disposable_email(email):
    domain = email.split('@')[-1].lower()
    disposable_domains = set([
        "mailinator.com", "10minutemail.com", "tempmail.io",
        "guerrillamail.com", "yopmail.com"
        # or load this list from a file
    ])
    return domain in disposable_domains

def validate_image(file):
    # Is file suitable dimensions
    # Is file < 250k
    # Is file an image
    return

 

class SignInForm(forms.Form):
    username    = forms.CharField(
        label="",
        max_length=16,
        widget=forms.TextInput(attrs={
        "class": "form-input",
        "id" : "signin-form-username",
        "name" : "username",
        "placeholder": "Username",
        "autofocus": True,
    }))
    password    = forms.CharField(
        label="",
        max_length=45,
        widget=forms.PasswordInput(attrs={
        "class": "form-input",
        "id"   : "signin-form-password",
        "name" : "password",
        "placeholder": "Password",
    }))
    
    
    
    
    
    
    
    
class JoinForm(forms.Form):
    first_name    = forms.CharField(
        label="",
        max_length=16,
        widget=forms.TextInput(attrs={
        "class": "form-input",
        "name" : "first_name",
        "placeholder": "Firstname",
        "autofocus": True,
    }))
    last_name    = forms.CharField(
        label="",
        max_length=16,
        widget=forms.TextInput(attrs={
        "class": "form-input",
        "name" : "last_name",
        "placeholder": "Lastname",
    }))
    username    = forms.CharField(
        label="",
        max_length=16,
        widget=forms.TextInput(attrs={
        "class": "form-input",
        "name" : "username",
        "placeholder": "Username",
    }))
    email   = forms.EmailField(
        label="",
        max_length=45,
        widget=forms.TextInput(attrs={
        "class": "form-input",
        "name" : "email",
        "placeholder": "Email",
    }))
    password    = forms.CharField(
        label="",
        max_length=45,
        widget=forms.PasswordInput(attrs={
        "class" : "form-input",
        "id"    : "join-form-password",
        "name"  : "password",
        "placeholder": "Password",
    }))
    confirm    = forms.CharField(
        label="",
        min_length = 8,
        max_length=45,
        widget=forms.PasswordInput(attrs={
        "class": "form-input",
        "name" : "password",
        "placeholder": "Confirm Password",
    }))
    
    
    def clean_email(self):
        print("DEBUG: clean_email")
        email = self.cleaned_data.get("email")
        if not email:
            print("DEBUG : no email")
            return email  # Let forms default 'required' handle this

        if is_disposable_email(email):
            print("DEBUG: disposable email")
            raise ValidationError("High Ho Silver! Away!", code="blocked")
        return email
            
    def clean_password(self):
        password = self.cleaned_data.get("password")
        validate_password_strength(password)
        return password
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm = cleaned_data.get("confirm")

        if password and confirm and password != confirm:
            self.add_error("confirm", "Passwords do not match.") # associates error with confirm field
        
            
            
    
class ValidateResetForm(forms.Form):
    email   = forms.EmailField(
        label="",
        widget=forms.TextInput(attrs={
        "class": "form-input",
        "name" : "email",
        "placeholder": "Email",
        "autofocus": True,
    }))
    def clean_email(self):
        email = self.cleaned_data.get("email")
        if not email:
            print("DEBUG : no email")
        return email  # Let forms default 'required' handle this     
            

class PasswordResetForm(forms.Form):

    password    = forms.CharField(
        label="",
        max_length=45,
        widget=forms.PasswordInput(attrs={
        "class" : "form-input",
        "id"    : "reset-form-password",
        "name"  : "password",
        "placeholder": "Password",
    }))
    confirm    = forms.CharField(
        label="",
        max_length=45,
        widget=forms.PasswordInput(attrs={
        "class" : "form-input",
        "id"    : "reset-form-confirm",
        "name"  : "confirm",
        "placeholder": "Confirm",
    }))
    
    def clean_password(self):
        password = self.cleaned_data.get("password")
        validate_password_strength(password)
        return password
    
class SecretCodeForm(forms.Form):
    secret_code = forms.IntegerField(
        label="",
        widget=forms.NumberInput(attrs={
            "class": "form-input",
            "name" : "secret_code",
            "placeholder": "Secret Code",
            "autofocus": True,
        })
    )
    
class pic_inputs(forms.Form):
    pass

class time_inputs(forms.Form):
    pass

class music_inputs(forms.Form):
    pass





class ProfileForm(forms.Form):
    
    banner = forms.ImageField(
                label='Banner', 
                required = False, 
                widget=forms.ClearableFileInput(
                    attrs={
                    'class': "choose-file-btn",
                    'id': 'banner-file-id',
                    }
                ))
    
    avatar = forms.ImageField(
                label='Avatar', 
                required = False, 
                widget=forms.ClearableFileInput(
                    attrs={
                    'class': "choose-file-btn",
                    'id': 'avatar-file-id',
                    }
                ))
    
    story = forms.CharField(
                label='A.K.A', 
                required=False, 
                max_length=320,
                widget=forms.TextInput(
                    attrs={
                        'class': "form-text",
                        'id': 'profile-story-id',
                        'size': 320
                    }
                ))
    
    caption = forms.CharField(
                label = 'Blurb', 
                required=False, 
                max_length=25,
                widget=forms.TextInput(
                    attrs={
                        'class':'form-input',
                        'id': 'profile-caption-id',
                        'size': 25,
                    }
                ))
    website = forms.URLField(
                label='Website',  
                required=False, 
                max_length=30,
                widget=forms.TextInput(
                    attrs={
                        'class':'form-input',
                        'id': 'profile-website-id',
                        'size': 30,
                    }
                ))
    def clean_avatar(self):
        avatar = self.cleaned_data.get("avatar")

        if not avatar:
            return avatar  # nothing uploaded, skip validation

        # Check file size
        if avatar.size > 100 * 1024:  # 100 KB
            raise ValidationError("Avatar must be under 50KB.")

        # Check image dimensions
        # try:
        #     img = Image.open(avatar)
        #     width, height = img.size
        #     if width > 100 or height > 100:
        #         raise ValidationError("Avatar must be under 100 pixels.")
        # except Exception:
        #     raise ValidationError("Invalid image file.")

        return avatar
    

    

    


'''
Form Validation

In Django forms, the clean_<fieldname>() method is a hook that is automatically run during form validation,
only if the field is present in self.fields.

Here’s the lifecycle:

1. You create a form instance (e.g. form = ValidateResetEmailForm(request.POST)).

2. You call form.is_valid() → this triggers Django’s validation process:

    Each field’s validators are run (e.g., EmailField ensures the value looks like an email).

    Then, if a method named clean_<fieldname>() exists (e.g., clean_email for the email field),
    Django will call it and pass in the already validated value (self.cleaned_data["email"]).

    If clean_<fieldname>() raises a ValidationError, that error is attached to the form for that field, 
    and form.is_valid() will return False.

    Otherwise, the returned value is stored back in cleaned_data["email"].

3. If all fields validate, Django finally calls the form-wide clean() method (if you’ve defined it), 
    where you can validate things that depend on multiple fields (like matching passwords).
'''