

from django.conf import settings
import os, json
from jeferzone_app.models import *
from django.core.cache import cache
from django.core.exceptions import FieldError, ObjectDoesNotExist
from django.core.files import File
from django.db.models import Q # enables OR logic in queries
from urllib.parse import urljoin, quote, quote_plus

# Paths
banner_path = os.path.join(settings.DB_SEED_DATA,"dev_profile_pics", "banner")
avatar_path = os.path.join(settings.DB_SEED_DATA,"dev_profile_pics", "avatar")


def set_instance_img(instance, field_name, image_path, image_name):
    print("#### set_instance_img ####")
    """
    Dynamically set an ImageField on a model instance.
    
    Args:
        instance: Model instance (e.g., Category object)
        field_name: Name of the ImageField (e.g., 'icon')
        image_path: Full path to the image file (e.g., '/path/to/people.jpg')
        image_name: Name for the saved file (e.g., 'people.jpg')
    """
    status = ""
    message = ""

    try:
        # Verify field exists and is ImageField
        # The _meta is the ORM API which has methods for manipulating the Models
        # https://docs.djangoproject.com/en/5.2/ref/models/meta/
        field = instance._meta.get_field(field_name)
        if not isinstance(field, models.ImageField): # returns True if field is of type models.ImageField
            print(f"DEBUG: {field_name} is not an ImageField")
            status = "error"
            message = f"{field_name} is not an ImageField"
            return status, message

        with open(image_path, 'rb') as image:
            # Set the ImageField dynamically using setattr
            setattr(instance, field_name, File(image, name=image_name))
            instance.save()  # Save to persist the file to MEDIA_ROOT
            # Set permissions
            os.chmod(instance.__getattribute__(field_name).path, 0o644)
        image.close()
            
    except FieldError as err:
        print(f"DEBUG: Invalid field {field_name}: {err}")
        status = "error"
        message = f"DEBUG: Invalid field {field_name}: {err}"
        return status, message
    except Exception as err:
        print(f"DEBUG: Failed to set ImageField {field_name} for {image_name}: {err}")
        status = "error"
        message = f"DEBUG: Failed to set ImageField {field_name} for {image_name}: {err}"
        return status, message
    status = "success"
    message = f"Image Successfully installed"
    return status, message

        

def seed_profile():
    # Clean start
    Profile.objects.all().delete()
    
    # Open profiles json
    profiles_json = os.path.join(settings.DB_SEED_DATA, "dev_profiles.json")
    try:
        with open(profiles_json,"r") as f:
            profiles_data = json.load(f)
    except FileNotFoundError as err:
        message = err
        status = "error"
        return status, message
    f.close()
    
    # iterate through each object in the array
    for profile in profiles_data:
        # get user
        try:
            user = User.objects.get(username = profile['username'])
        except ObjectDoesNotExist as err:
            message = (f"Object Does Not Exist {profile['username']}: {err}")
            status = "error"
            return status, message
        except Exception as err:
            message = (f"Error: {profile['username']}: {err}")
            status = "error"
            return status, message
            
    
        # Create new profile for user
        try:
            seed_data = profile["profileSeedData"]
            new_profile = Profile(
                user_121 = user,
                story = seed_data["story"],
                caption = seed_data["caption"],
                website = seed_data["website"]
            )
            new_profile.save()
        except Exception as err:
            message = (f"Cant create Profile for {profile['username']}: {err}")
            status = "error"
            return status, message
        
        # install banner
        image_name = seed_data["banner"]
        path = os.path.join(banner_path, image_name)
        status, message = set_instance_img(new_profile, "banner", path, image_name )
            
        # install avatar
        image_name = seed_data["avatar"]
        path = os.path.join(avatar_path, image_name)
        status, message = set_instance_img(new_profile, "avatar", path, image_name )
            
        new_profile.save()
    
    status = "success"
    message = "Profiles Seeded"
    return status, message


def unseed_profile():
    try:
        Profile.objects.exclude(Q(user_121__is_superuser=True) | Q(user_121__is_staff=True)).delete()
    except Exception as err:
        message = f"Error deleting Profile: {err}"
        status = "error"
        return status, message
    message = f"Profile table cleared"
    status = "success"
    return status, message  

def seed_user():
    
    # clean start
    User.objects.exclude(Q(is_superuser=True) | Q(is_staff=True)).delete()
    
    # open dev_users.json
    dev_users_file = os.path.join(settings.DB_SEED_DATA, "dev_users.json")
    try:
        with open(dev_users_file, "r") as f:
            dev_users_json = json.load(f)
    except FileNotFoundError as err:
        message = (f"Error opening dev_users.json: {err}")
        status = "error"
        return status, message
    f.close()
    
    # retrieve data from parsed json
    user_set = dev_users_json["user_set"]
    doodle_db_users = dev_users_json["doodle_db_users"]
    
    try:
        # Create The New Users
        for user in doodle_db_users:
            new_user = User.objects.create_user(
                                        username=user["username"], 
                                        email=user["email"], 
                                        password=user["password"], 
                                        user_type=user["user_type"])
            new_user.save()
    except Exception as err:
        message = (f"Error creating user: {err}")
        status = "error"
        return status, message
    # success
    message = "Users Seeded"
    status = "success"
    return status, message  


def unseed_user():
    try:
        User.objects.exclude(Q(is_superuser=True) | Q(is_staff=True)).delete()
    except Exception as err:
        message = f"Error deleting User: {err}"
        status = "error"
        return status, message
    message = f"User table cleared, Superuser and Staff preserved"
    status = "success"
    return status, message  



def seed_superuser():
    
    # open dev_users.json
    dev_staff_file = os.path.join(settings.DB_SEED_DATA, "dev_staff.json")
    try:
        with open(dev_staff_file, "r") as f:
            dev_staff_json = json.load(f)
    except FileNotFoundError as err:
        message = (f"Error opening dev_staff.json: {err}")
        status = "error"
        return status, message
    f.close()
    
    # retrieve data from parsed json
    boss_user = dev_staff_json["boss"]
    boss_profile = dev_staff_json["boss_profile"]
    
    # Delete existing superuser (to ensure only one exists)
    User.objects.filter(username="doodle_boss").delete()
    
    try:
        # Create new superuser
        new_su_user = User.objects.create_superuser(
            boss_user["username"], 
            boss_user["email"], 
            boss_user["password"]
        )
        # No need to set is_staff or is_superuser, create_superuser handles this
        new_su_user.save()  # Not strictly necessary, as create_superuser saves the user
    except Exception as err:
        message = f"Couldnt create superuser: {err}"
        status = "error"
        return status, message  
    
    try:
        # Create SU Profile
        new_profile = Profile(
            user_121= new_su_user,
            story   = boss_profile["story"],
            caption = boss_profile["caption"]
        )
        new_profile.save()
    except Exception as err:
        message = f"Couldnt create superuser: {err}"
        status = "error"
        return status, message 
        
    try:
        # install banner
        image_name = boss_profile["banner"]
        path = os.path.join(banner_path, image_name)
        status, message = set_instance_img(new_profile, "banner", path, image_name )
    except Exception as err:
        message = f"Couldnt create superuser: {err}"
        status = "error"
        return status, message 
         
    try:   
        # install avatar
        image_name = boss_profile["avatar"]
        path = os.path.join(avatar_path, image_name)
        status, message = set_instance_img(new_profile, "avatar", path, image_name )
            
        new_profile.save()
    except Exception as err:
        message = f"Couldnt create superuser: {err}"
        status = "error"
        return status, message 
    
    # else all is good
    message = "Superuser created"
    status = "success"
    return status, message  
        
    
    
    
 

#################################################################################
#
# Clearout Database 
#
################################################################################# 
def wipe_database():
    
    try:
        User.objects.all().delete
        print("User Cleared")
        Profile.objects.all().delete()
        print("Profile Cleared")
        
        
    except Exception as err:
        message = f"Error Wiping {err}"
        status = "error"
        return status, message 
    
    message = f"Wipout"
    status = "success"
    return status, message 
        
        
        
   
   
   
   
   
   
   
   
   
   
   
   
   

     
     
 