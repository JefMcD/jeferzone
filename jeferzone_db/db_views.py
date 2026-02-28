


# Standard
from django.conf import settings
from django.shortcuts import render

# Database
from jeferzone_app.models import *
from django.contrib.admin.views.decorators import staff_member_required

# Modules - the seed and unseed functions 
from jeferzone_db.seed_db import *

# Managing Database Tables
##############################
@staff_member_required
def jeferzone_db(request):
    return render(request, "jeferzone_db/jeferzone_db.html")


# Note superser is not reset along with the regular doodlers
@staff_member_required
def reset_su(request):
    status, message = seed_superuser()
    return render(request, "jeferzone_db/jeferzone_db.html", {"message": message})
        

@staff_member_required
def reset_users(request):
    # Seed User Data
    status, message = seed_user()
    return render(request, "jeferzone_db/jeferzone_db.html", {"message": message})

@staff_member_required
def delete_users(request):
    status, message = unseed_user()
    return render(request, "jeferzone_db/jeferzone_db.html", {"message": message})


@staff_member_required
def reset_profiles(request):
    status, message = seed_profile()
    return render(request, "jeferzone_db/jeferzone_db.html", {"message": message})

@staff_member_required
def delete_profiles(request):
    status, message = unseed_profile()
    return render(request, "jeferzone_db/jeferzone_db.html", {"message": message})
 

@staff_member_required
def clear_db(request):
    status, message = wipe_database()
    return render(request, "jeferzone_db/jeferzone_db.html", {"message": message})



@staff_member_required
def inactive(request):
    return render(request, "jeferzone_db/jeferzone_db.html", {"message":"Button Inactive"})


