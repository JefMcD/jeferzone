from django.contrib import admin

# Register your models here.
from django.contrib import admin
from django.contrib import messages
from .models import *
from django.shortcuts import redirect

# $ python3 manage.py createsuperuser --username=doodle_boss --email=doodle@boss.com


# Register your models here.

admin.site.register(User)
admin.site.register(Profile)
