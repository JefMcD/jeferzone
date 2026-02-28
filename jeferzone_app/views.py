# Standard
from django.conf import settings
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import reverse
from django.shortcuts import render, redirect, get_object_or_404
from django.template.loader import render_to_string  
from django.contrib.staticfiles import finders
import random, math
import time, datetime

# email
from django.core.mail import send_mail, EmailMultiAlternatives
from django.utils.html import format_html

# API
import json, requests,  html
from django.core.exceptions import ObjectDoesNotExist
from requests.exceptions import RequestException, HTTPError
from django.http import JsonResponse
from urllib.parse import urljoin, quote, quote_plus

# Authentication
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required

# Database
from .models import *

# File Handling
import os, re
from decouple import config

# Forms
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.middleware.csrf import get_token
from .forms import *

# Image Handling
from PIL import Image
from django.core.files import File
from django.core.files.images import ImageFile


# Create your views here.

# SEO
def front_page(request):
    return render(request, "jeferzone_app/index.html", {
        "message": "Hello World."
    })
    
def load_app(request):
    print(f"rendering the load app page")
    return render(request, "jeferzone_app/load_app.html", {
        "message": "Page containing the root div to load the app"
    })

def check_session(request):
    return JsonResponse({
        "sessionid": request.session.session_key,
        "is_authenticated": request.user.is_authenticated,
        "username": request.user.username if request.user.is_authenticated else None,
        "session_data": dict(request.session),  # Debug session contents
    }, status=201) # (201 Ok)
    
def robots_txt(request):
    content = render_to_string("jeferzone_app/seo/robots.txt")
    return HttpResponse(content, content_type="text/plain")

def sitemap_xml(request):
    content = render_to_string("jeferzone_app/seo/sitemap.xml")
    return HttpResponse(content, content_type="application/xml")
    
# End SEO
    
    
    
# @ensure_csrf_cookie sets a cookie in the browser that persists across requests
@ensure_csrf_cookie # A call to this endpoint will set the csrf_token in the browser. That cookie is what React should pick up from document.cookies and send in future POSTs.
def get_csrf_token(request):
# This endpoint is used to initialise the app when React is on port 5734 and using its own index.html. The csrf has to be prompted since Django isnt rendering the index
    # csrf_token = get_token(request) # This generates a token, but its different from the one set in the browser so not much use
    return JsonResponse({"message":"csrf token set in the browser"}, status=204) # 204 No Content


# The initial_data route is used by the app in dev mode to fetch the initialization data
# This is because the CLient is using its own index.html so doesnt have the Django payload since Django isnt rendering the index.html
def initial_data(request):
    time.sleep(0.25)
    if request.method != "POST":
        return JsonResponse({"error": "API: Must be POST"}, status=405)
    
    # keep user session alive
    request.session.modified = True 
    
    fren, fren_profile, is_auth = whois_user(request) # either guest, boss or fren instance
    
    default_profile = {
        "is_authenticated": is_auth,
        "username"        : "Doodler",
        "initial_section" : "draw-section",
        "max_subcategories": fren.max_subcategories,
        "max_queries"      : fren.max_queries,
        "banner"   : None,
        "avatar"   : None,
        "story"    : None,       
        "caption"  : None,
        "website"  : None
    }
    
    if is_auth:
        try:
            fren = User.objects.get(pk=request.user.id)
            initial_data = {
                "is_authenticated": is_auth,
                "username"        : fren.username,
                "initial_section" : "draw-section",
                "max_subcategories": fren.max_subcategories,
                "max_queries"      : fren.max_queries,
                "banner"   : fren.profile.banner.url if fren.profile.banner else None,
                "avatar"   : fren.profile.avatar.url if fren.profile.banner else None,
                "story"    : fren.profile.story,       
                "caption"  : fren.profile.caption,
                "website"  : fren.profile.website
            }
        except Exception as err:
            initial_data = default_profile
    else:
        initial_data = default_profile

    print(f"max_subcategories = {initial_data['max_subcategories']}")

        
    return JsonResponse({"initial_data":initial_data}, status=201)
        
        
# This is the start point when the app is running in hotdog mode with the client built-in 
# eg http://127.0.0.1:8000/ is reqested from the browser or in the live production build
@ensure_csrf_cookie
def app_start(request):
    fren, fren_profile, is_auth = whois_user(request) # either guest, boss or fren instance
    
    # set default initialization values
    initial_data = {
        "is_authenticated": is_auth,
        "username"        : "Doodler",
        "initial_section" : "draw-section",
        "max_subcategories": fren.max_subcategories,
        "max_queries"      : fren.max_queries,
        "banner"   : "",
        "avatar"   : "",
        "story"    : "",       
        "caption"  : "",
        "website"  : ""
    }
    
    # keep user session alive
    request.session.modified = True 
    if is_auth:
        try:
            fren = User.objects.get(pk=request.user.id)
            initial_data = {
                "is_authenticated": is_auth,
                "username"        : fren.username,
                "initial_section" : "draw-section",
                "max_subcategories": fren.max_subcategories,
                "max_queries"      : fren.max_queries,
                "banner"   : fren.profile.banner.url if fren.profile.banner else None,
                "avatar"   : fren.profile.avatar.url if fren.profile.avatar else None,
                "story"    : fren.profile.story,       
                "caption"  : fren.profile.caption,
                "website"  : fren.profile.website
            }
        except Exception as err:
            print(f"DEBUG: {err}")
    
    # Convert initial data into a JSON string
    raw_json=json.dumps(initial_data)

    # Escape `<` to prevent `</script>` injection
    safe_json = raw_json.replace("</", "<\\/")
    return render(request, "jeferzone_app/load_app.html", {
        "initial_data_json": safe_json
    })
 
 
@ensure_csrf_cookie # login() should trigger the csrf middleware to drop a fresh csrf token, but belt and braces never hurt nobody. supply fresh csrf when the login rotates the session
def signin(request):
    print("############# Sign In ##################")
    
    # Bounce if Not POST
    if request.method != "POST":
        # request is not POST
        print(f"DEBUG: Not POST > {request.method}")
        return JsonResponse({"error":"Not POST"}, status=400)
         
    # unpack FormData
    print("DEBUG: Unpack form")
    form_data = request.POST
    signin_form = SignInForm(form_data) #  convert to Django
    
    print("DEBUG: Validating form")
    # validate
    if not signin_form.is_valid():
        print(f"DEBUG: signin_form is invalid")
        form = signin_form.cleaned_data
        username_exists = User.objects.fetch(username = form["username"]).exists()
        if username_exists:
            fren = User.objects.get(username = form["username"])
        else:
            print("DEBUG: username doesnt exist")
            
        # form invalid. return form with error
        errors = signin_form.errors # dictionary of errors
        # Build a custom error summary
        error_messages = []
        if 'password' in errors:
            error_messages.append("Password wrong.")
        if 'username' in errors:
            error_messages.append("Username wrong.")

        summary_message = " | ".join(error_messages) or "Unhappy accident."
        return JsonResponse({"error":summary_message},status=406) # (406 Unacceptable)
    else:
        print("DEBUG: Form is Valid")
        form = signin_form.cleaned_data
        # Django's authenticate()
        fren = authenticate(request, username=form["username"], password=form["password"])
        if fren is None:
            return JsonResponse({"error": f"Invalid Username or Password. Remember, use your username not your email and to beCaSe SeNsItIvE!"}, status=404)    
        try:
            
            # login automatically rotates the session (for security) and manages CSRF correctly
            login(request, fren)
        except Exception as err:
            print("DEBUG: Error logging fren in")
            return JsonResponse({"error": f"API: Cany signin user ${err}"},status=501)
        
        return JsonResponse({
            "is_authenticated": fren.is_authenticated,
            "username"        : fren.username,
            "banner"  : fren.profile.banner.url if fren.profile.banner else None,
            "avatar"  : fren.profile.avatar.url if fren.profile.avatar else None,
            "story"   : fren.profile.story,
            "caption" : fren.profile.caption,
            "website" : fren.profile.website
            }, status=201)
        
    


def validate_join_form(request):
    print("################# Join: validate_join_form ################")
    
    if request.method != "POST": 
        print(f"DEBUG: Not POST > {request.method}") # request is not POST
        return JsonResponse({"error": "API: POST Only"}, status=400)
    
    # Create Session if None exists
    if not request.session.session_key:
        print("DEBUG: No session. Creating new session")
        request.session.modified = True # Force session creation
    else:
        print(f"DEBUG: Using session: {request.session.session_key}")

    # Unpack request.POST. This is where the formData from the client is
    join_form = JoinForm(request.POST) # convert to Django form for validation
    
    # Bounce if Username taken
    form_username = request.POST["username"]
    username_exists = User.objects.filter(username=form_username).exists()
    print(f"username {form_username} exists : {username_exists}")
    if username_exists:
        return JsonResponse({"error": f"username {form_username} already in use"}, status=409) # (409 Conflict)
    
    # Bounce if email already being used
    form_email = request.POST["email"]
    email_exists = User.objects.filter(email=form_email).exists()
    print(f"email {form_email} exists : {email_exists}")
    if email_exists:
        return JsonResponse({"error": f"email {form_email} already in use"}, status=409) # (409 Conflict)

    print(f"DEBUG: Verify form and return")
    # Verify form
    if not join_form.is_valid():
        print(f"DEBUG: join_form is invalid {join_form.errors}") # return form with error
        errors_dict = join_form.errors # dictionary of errors. Build a custom error summary
        error_messages = []
        errors = join_form.errors.as_data() #form.errors.as_data() gives you the raw ValidationError objects (not just strings).
        if 'email' in errors:
            print("DEBUG: email in error")
            for err in errors["email"]:
                if err.code == "blocked":
                    error_messages.append("Ride Tonto!") # spam error
                else:
                    error_messages.append("Invalid email address.")
        if 'confirm' in errors:
            error_messages.append("Password or confirmation issue.")
        if 'password' in errors:
            error_messages.append("Password must be min 8 characters and contain, upper case, lower case and numbers.")
        if 'username' in errors:
            error_messages.append("Username unavailable.")

        summary_message = " | ".join(error_messages) or "There was a problem with your submission."

        return JsonResponse({ "error": summary_message},status=406) # 406 Not Acceptable
        
    else:
        print("join_form is valid") # Save user data to session
        request.session["pending_user_data"]=join_form.cleaned_data
        
        # Generate random six digit code
        secret_code =  random.randint(100000,999999)
        
        # Save Secret Code to Session
        request.session["pending_secret_code"] = secret_code
        
        # Save Session
        request.session.modified=True
        request.session.save()
                    
        # email code to user
        send_secret_code(join_form.cleaned_data["email"], secret_code)
        print(f"DEBUG: Secret Code {secret_code}")

        return JsonResponse({"message":"Form Valid"}, status=201)
 
            

        
  
def send_secret_code(email, code):
    subject = "%d Sketch Draw Doodle Verify"%code
    sender = "alfie@sketchdrawdoodle.com"
    to_list = [email]

    # Plain-text version (fallback)
    text_content = (
        "Please confirm this is the right address for your new account.\n"
        f"Your verification code is: {code}\n"
        "Verification codes expire after two hours.\n\n"
        "Thanks,\nAlfie"
    )

    # HTML version with bold and large code
    html_content = f"""
        <html>
        <body style="font-family: sans-serif; font-size: 16px; color: #333;">
            <p>There’s one quick step you need to complete before creating your Sketch Draw Doodle account.</p>
            <p>Please enter the following verification code:</p>
            <p style="font-size: 32px; font-weight: bold; color: #2a9d8f;">{code}</p>
            <p>This code will expire after two hours.</p>
            <br>
            <p>Thanks,<br>Alfie</p>
            <p>send new confirmation code</p>
        </body>
        </html>
    """

    msg = EmailMultiAlternatives(subject, text_content, sender, to_list)
    msg.attach_alternative(html_content, "text/html")
    msg.send()


def is_secret_code_correct(request, form_code):
    expected_code = int(request.session.get("pending_secret_code"))
    is_valid = False
    if form_code == expected_code:
        is_valid = True

    return is_valid

#Process the verify form containing the secret key
@ensure_csrf_cookie # supply fresh csrftoken when the login rotates the session
def create_new_user(request):
    print("DEBUG: ##### Join: create_new_user ########")
    
    # Bounce if No session exists
    if not request.session.session_key:
        return JsonResponse({"error": "No Session Data."}, status=404)
    else:
        print(f"DEBUG: Using session: {request.session.session_key}")
     
    # Bounce if not POST
    if request.method != "POST":
        print("DEBUG: Request is Not POST") # return error 400 (Bad Request)
        return JsonResponse({"error": "POST Only"}, status=400)

    # Unpack the form
    verify_form = SecretCodeForm(request.POST) # Convert formData to Django form for Validation
    
    # Unpack session data
    try:
        user_session_data = request.session.get("pending_user_data")
    except Exception as err:
        # Cant get session data: Bounce form with error 404 (Not Found)
        return JsonResponse({ "error":f"API: No Session Data {err}."}, status=404)
      
    if not verify_form.is_valid():
        # Form invalid
        print("DEBUG: form invalid")
        print(verify_form.errors)
        # bounce form with error 418 (Im a teapot)
        return JsonResponse({"error": "secret code rejected"},status=418) 


    # Form is Valid
    print("DEBUG: form is valid")
    
    # retrieve form cleaned data
    form_cleandata = verify_form.cleaned_data
    
    # Check secret code against the one in session data
    input_code = int(form_cleandata["secret_code"])
    valid_code = is_secret_code_correct(request, input_code)
    if not valid_code:
        print("DEBUG: Wrong Secret Code") 
        return JsonResponse({"error": "secret code rejected"},status=406) # Bounce form with error 406 (Unacceptable)
    
    # codes match and all is good. Create New user in the database
    try:
        print("DEBUG: try create user")
        # create user
        new_user = User.objects.create_user(
            first_name = user_session_data["first_name"],
            last_name  = user_session_data["last_name"],
            username   = user_session_data["username"],
            email      = user_session_data["email"],
            password   = user_session_data["password"]
        )
        
        # create corrosponding profile
        new_profile = Profile(
            user_121 = new_user,
            story = "Im a new sketchdrawdoodler and heres what I like",
            caption = "Why Im a fox of course!",
            website = "www.sketchdrawdoodle.com",
        )
        
        # insert default images from static data into profile
        # default_banner_path = finders.find("jeferzone_app/images/default_banner.jpg")
        # default_avatar_path = finders.find("jeferzone_app/images/default_avatar.jpg")
        # # banner
        # if default_banner_path:
        #     with open(default_banner_path, "rb") as image:
        #         new_profile.banner.save("default_banner.jpg", File(image))
        # # avatar
        # if default_avatar_path:
        #     with open(default_avatar_path, "rb") as image:
        #         new_profile.avatar.save("default_avatar.jpg", File(image))
        
        new_profile.save()
        
        # clear session data
        request.session.pop("pending_user_data", None)
        request.session.pop("pending_secret_code", None)
        
        # Save Session
        request.session.modified=True
        request.session.save()
        
    except Exception as err:
        print("DEBUG: except create user")
        return JsonResponse({"error": f"API: Error creating a User | {err}"}, status=501)
    
    try:
        print("DEBUG: login user") 
        # login rotates the session creating a new session id invalidating the current browser csrftoken
        login(request, new_user) # login New User
    except Exception as err:
        print(f"DEBUG: Error logging in {err}")
        return JsonResponse({"error": f"API: Cant Login {err}"}, status=501)
    
    print(f"DEBUG: is_authenticate: {new_user.is_authenticated}")
    return JsonResponse({
        "is_authenticated"  : new_user.is_authenticated,
        "username"          : new_user.username,
        "banner"    : new_profile.banner.url,
        "avatar"    : new_profile.avatar.url,
        "story"     : new_profile.story,
        "caption"   : new_profile.caption,
        "website"   : new_profile.website
        }, status=201)


   


@login_required
def signout(request):
    print(" ################### signout ##############")
    # Bounce If not GET request
    if request.method != "GET":
        print("DEBUG: Request Not GET")
        return JsonResponse({"error": f"Request Not GET."}, status=400)
    
    print(f"DEBUG: Signing Out and Clearing session: {request.session.session_key}")
    
    logout(request)
    
    if request.session.session_key:
        request.session.flush() # Clear session if still exists after logout
    
    print(f"DEBUG: Existing session flushed. sessionId: ->{request.session.session_key}<-")
        
    # Create New temporary session to prepare for a new signin flow
    request.session.create()
    request.session.save()
    print(f"DEBUG: Fresh session started. sessionId:{request.session.session_key}")
        
    return JsonResponse({"message":"Doodle ya later!"}, status=201)




@ensure_csrf_cookie 
def set_new_password(request):
    if request.method != "POST":
        print("DEBUG: Request is Not POST")
        return JsonResponse({"error": "POST Only"}, status=400) # (Bad Request)
    
   # Bounce if No session exists
    if not request.session.session_key:
        return JsonResponse({"error": "No Session Data."}, status=404)
    else:
        print(f"DEBUG: Using session: {request.session.session_key}")
        
    
    # unpack formData
    password_form = PasswordResetForm(request.POST)
    
    #validate form 
    if not password_form.is_valid():
        errors_dict = password_form.errors # errors dictionary
        return JsonResponse({"error":f"Invalid Password reset form, {errors_dict}"}, status=406) # (406) Invalid
    
    
    print("DEBUG: New Password form valid")
    
    # Update user password
    try:
        # get user email from session
        user_email = request.session.get("user_email")
        print(f"DEBUG: user_email {user_email}")
        
        cleaned_form = password_form.cleaned_data
        print(f"DEBUG: {cleaned_form}")
        
        for key in cleaned_form:
            print(f"DEBUG: {key}: {cleaned_form[key]}")
        
        # update user password
        fren = User.objects.get(email = user_email)
        fren.set_password(cleaned_form["password"])
        fren.save()
        print("DEBUG: password saved")
        
        # Refresh the session with the new hash so they don’t get logged out, because password changed
        update_session_auth_hash(request, fren)
        
        print("DEBUG: Logging in")
        # login user
        login(request, fren)
    except Exception as err:
        print(f"DEBUG: {err}")
        return JsonResponse({"error":f"Error updating password. {err}"}, status=500)
    
    context={
        "is_authenticated": fren.is_authenticated,
        "username"        : fren.username,
        "initial_section" : "welcome-section",
        "banner"   : fren.profile.banner.url if fren.profile.banner else None,
        "avatar"   : fren.profile.avatar.url if fren.profile.banner else None,
        "story"    : fren.profile.story,       
        "caption"  : fren.profile.caption,
        "website"  : fren.profile.website
    }
    print("DEBUG: All is well returning status 201")
    return JsonResponse(context, status=201)

        
        
        
           

def verify_secret_code(request):
    if request.method != "POST":
        print("DEBUG: Request is Not POST")
        return JsonResponse({"error": "POST Only"}, status=400) # (Bad Request)
    
   # Bounce if No session exists
    if not request.session.session_key:
        return JsonResponse({"error": "No Session Data."}, status=404)
    else:
        print(f"DEBUG: Using session: {request.session.session_key}")

    # Unpack the form
    verify_form = SecretCodeForm(request.POST) # Convert formData to Django form for Validation
      
    if not verify_form.is_valid():
        # Form invalid
        print("DEBUG: form invalid")
        print(verify_form.errors)
        # bounce form with error 418 (Im a teapot)
        return JsonResponse({"error": "secret code rejected"},status=418) 

    # Form is Valid
    print("DEBUG: form is valid")
    
    # retrieve form cleaned data
    form_cleandata = verify_form.cleaned_data
    
    # Check secret code against the one in session data
    input_code = int(form_cleandata["secret_code"])
    valid_code = is_secret_code_correct(request, input_code)
    if not valid_code:
        print("DEBUG: Wrong Secret Code") 
        return JsonResponse({"error": "secret code rejected"},status=406) # Bounce form with error 406 (Unacceptable)
    
    # codes match and all is good.
    return JsonResponse({"message": "success"}, status=201)






    

def request_password_reset(request):
    print("########### validate_reset_email ############")
    
    if request.method != "POST":
        print("DEBUG: Request is Not POST")
        return JsonResponse({"error": "POST Only"}, status=400) # (Bad Request)

    print(f"DEBUG: session key {request.session.session_key}")

    # Create a temporary session to handle password reset
    request.session.flush()
    request.session.create()    
     
    # Unpack formData
    form_email = request.POST["email"]
    print(f"DEBUG: Unpacked email {form_email}")
    # Validate Reset Form
    reset_email_form = ValidateResetForm(request.POST)
    
    # Bounce if user with email doesnt exist
    email_exists = User.objects.filter(email=form_email).exists()
    print(f"DEBUG: email {form_email} exist : {email_exists}")
    if not email_exists:
        return JsonResponse({"error": f"email {form_email} unknown"}, status=404) # (404 Not Found)

    # Bounce if form otherwise invalid
    if not reset_email_form.is_valid():
        print("DEBUG: Form Invalid")
        return JsonResponse({"error": f"API: {reset_email_form.errors}"}, status=406) # 406 (Unacceptable)
    
    # reset_form is valid send verify token to the users email
    
    # Save user email to session
    #form_cleandata = verify_form.cleaned_data
    
    # Check secret code against the one in session data
    #input_code = int(form_cleandata["secret_code"])
    
    
    clean_form = reset_email_form.cleaned_data
    print(f"DEBUG: form email cleaned_data {clean_form['email']}")
    request.session["user_email"]=clean_form["email"]
    
    # Generate random six digit code
    secret_code =  random.randint(100000,999999)
    
    print(f"DEBUG: secret code {secret_code}")
    
    # Save Secret Code to Session
    request.session["pending_secret_code"] = secret_code
    
    # Save Session
    request.session.modified=True
    request.session.save()
    
    check = request.session.get("user_email")
    print(f"DEBUG: session email = {check}")
                
    # email code to user
    send_secret_code(clean_form["email"], secret_code)
    print(f"DEBUG: Secret Code {secret_code}")

    return JsonResponse({"message":"Form Valid"}, status=201)









#######################################################################
#
#   User Profile
#
#######################################################################
def update_profile(request):
    print("######## update_profile ############")
    
    # Debug: Iterate through request.FILES
    print("FILES data:")
    for key, file in request.FILES.items():
      print(f"Key: {key}, File Name: {file.name}, Size: {file.size}, Content Type: {file.content_type}")

    # Bounce request if not POST
    if request.method != "POST":
        return JsonResponse({"error":"Not POST"}, status=400)

 
    # Get user and profile instances
    try:
        fren = request.user
        print(f"DEBUG: fren = {fren.username}")
        profile = get_object_or_404(Profile, user_121=fren)
        print(f"DEBUG: profile = {profile.id}")
    except Exception as err:
        return JsonResponse({"error":f"{err}"}, status=500)
      
      
    # import the request form into the Django-form
    try:
        profile_form = ProfileForm(request.POST, request.FILES)
    except Exception as err:
        return JsonResponse({"error":f"form mismatch error = {err}"}, status=500)
        
    # validate form
    if not profile_form.is_valid():
        print(f"DEBUG: update profile form invalid")
        errors_dict = profile_form.errors # dictionary of errors
        error_messages = []         
        errors = profile_form.errors.as_data() # gives raw validation errors
        if "banner" in errors:
            error_messages.append("Banner not suitable. Must be a valid image format and under 250k")
        if "avatar" in errors:
            error_messages.append("Avatar not suitable. Must be a valid image format and under 50k")
        if "story" in errors:
            error_messages.append("Story field faied validation")
        if "caption" in errors:
            error_messages.append("Caption field faied validation")
        if "website" in errors:
            error_messages.append("Website field failed validation")

        summary_message = " | ".join(error_messages) or "There was a problem with your submission."
        return JsonResponse({"error" : f"Form error. {summary_message}"}, status=406)


    print("DEBUG: Profile update form is valid")
    # update database with values from the form
    try:
        # If no new file uploaded keep the current one
        if profile_form.cleaned_data.get("banner"): #if banner exists update the profile 
            profile.banner = profile_form.cleaned_data.get("banner")
            
        if profile_form.cleaned_data.get("avatar"):
            profile.avatar = profile_form.cleaned_data.get("avatar") 
            
        print("DEBUG: handled images")    
        # Update inputs if they're in the form
        if profile_form.cleaned_data.get("story"):
            profile.story = profile_form.cleaned_data.get("story")
        if profile_form.cleaned_data.get("caption"):
            profile.caption = profile_form.cleaned_data.get("caption")
        if profile_form.cleaned_data.get("website"):
            profile.website = profile_form.cleaned_data.get("website")
        print("DEBIG: handled inputs")
        profile.save()
        print("DEBUG: saved profile")
    except Exception as err:
        return JsonResponse({"error":f"{err}"}, status=500)
        
        
    # compose the return data  
    try:
        profile_data = {
            "banner" : profile.banner.url,
            "avatar" : profile.avatar.url,
            "caption": profile.caption,
            "story"  : profile.story,
            "website": profile.website
        }
    except Exception as err:
        return JsonResponse({"error": err}, status=500)
    
    # All Good return profile_data
    return JsonResponse({"profile_data":profile_data}, status=201)



def get_category_and_drill_data(request):
    # time.sleep(0.25)
    if not request.method == "GET":
        return JsonResponse({"error":"request must be GET"}, status=400) # 400 - Bad Request
        
    # https://docs.djangoproject.com/en/5.2/ref/models/querysets/#values
    # .values returns a query set of dicts for each instance (defaults to objects.all())
    # list() iterates over the query set and evaluates it. Each dict get added to a standard python list

    try:
        categories = list(Category.objects.values("id", "name", "description", "icon"))

        # .value() only returns relative path for ImageField so Build MEDIA_URL-relative paths
        for category in categories:
            # pops the "icon" item from the dict and returns its value. value joined with media url and assigned to c["media_url"]
            category["image_url"] = urljoin(settings.MEDIA_URL, category.pop("icon") or "")
    except Exception as err:
        return JsonResponse({"error":err}, status=500) # 500 server error
    
    # get all the drill options
    drill_list = []
    try:
        # Get all PracticeTime objects and prefecth all associated drills through the reverse lookup (Avoid N+1 Query Bomb)
        drill_set = Drill.objects.prefetch_related('step_set').all()
        for drill in drill_set:
            practice_data = {
                "id": drill.id,
                "mode": drill.practice_mode,
                "description": drill.description,
                "duration_secs": drill.duration_secs,
                "is_pro": drill.is_pro,
                "steps": list(drill.step_set.values("num_pics", "step_order", "display_time").order_by("step_order")  # important!
                )
            }
            drill_list.append(practice_data)
    except Exception as err:
        return JsonResponse({"error":err}, status=500) # 500 server error
    # for drill in drill_list:
    #     print("######## Drill Data #########")
    #     for key in drill:
    #         print(f"{key}: {drill[key]}")
    # else all is good
    return JsonResponse({
        "category_payload": categories,
        "drill_payload": drill_list
    }, status=200) # 200 - OK 

def get_subcategory_options(request, category_id):
    time.sleep(0.3)
    if not request.method == "GET":
        return JsonResponse({"error":"request must be GET"}, status=400) # 400 - Bad request
    
    try:
        category = Category.objects.get(pk=category_id)
        subcategories = Subcategory.objects.filter(category_fk = category)
    except Exception as err:    
        return JsonResponse({f" get_subcategory_options() error: category_id == {category_id}": err}, status=500)
        
    try:
        subcategories_list = list(subcategories.values("id", "name", "description", "icon"))

        # .value() only returns relative path for ImageField so Build MEDIA_URL-relative paths
        for sub in subcategories_list:
            sub["image_url"] = urljoin(settings.MEDIA_URL, sub.pop("icon") or "")
    except Exception as err:
        return JsonResponse({"error": err}, status=500)
    
    # else all is Good
    return JsonResponse({"subcategory_payload": subcategories_list}, status=200) # 200 - OK





#######################################################################
#
# whois_user()
#
# return the User, UserProfile and is_authenticated status for the 
# current user
#
######################################################################
def whois_user(request):
    is_auth = request.user.is_authenticated
    if is_auth:
        # Get User Instance
        fren = request.user # request.user is already the authenticated user instance
        if fren.is_superuser: # Has No Profile. Proceed as Boss
            fren_profile = None # guest and boss have no profile. only fren has profile
            # max_subcategories = 10
            # max_queries = 50
        else:
            # Get Profile and Proceed as Fren
            try:
                profile_exists = Profile.objects.filter(user_121=fren).exists()
                if profile_exists:
                    fren_profile = Profile.objects.get(user_121=fren) # No Profile, Profile == None (Django superuser can be logged in and is_auth = true but has no profile)
                else:
                    return JsonResponse({"error", f"ERROR: User {fren.username} has No Profile!"})
            except Exception as err:
                return JsonResponse({"error":f"ERROR: Retrieving Profile for {fren.username}"})
            # max_subcategories = 3
            # max_queries = 6
    else:
        # If No login, request.user is AnonymousUser(Not a User Instance!)
        # Proceed as Guest User
        fren = User.objects.get(username = "guest")
        fren_profile = None
        # max_subcategories = 1
        # max_queries = 2
        
    return fren, fren_profile, is_auth









########################################################################################
#
# Routes for static pages
#
########################################################################################
def welcome(request):
    return render(request, "jeferzone_app/index.html",{
        "message": "Haroomba Doodler!"
    })
    
def coffee(request):
    return render(request, "jeferzone_app/coffee.html",{
        "message": "Support SketchDrawDoodle"
    })

def journey(request):
    return render(request, "jeferzone_app/journey.html",{
        "message": "Teaching with SketchDrawDoodle"
    })
def education(request):
    return render(request, "jeferzone_app/education.html",{
        "message": "Upgrade your skills and your students skills"
    })

def contact(request):
    return render(request, "jeferzone_app/contact.html", {
        "message": "What on yer mind?"
    })























































#===============================================================================================================
#===============================================================================================================

# select_related and prefetch_related
#
# SELECT RELATED
#
# captures all related data through a foreign key in one query
# This optimizes database queries when selected the queries for a subcategory

# example in Django Docs

# One Blog can have many Entry objects.
# Each Entry belongs to one Blog (via a ForeignKey).

# from django.db import models

# class Blog(models.Model):
#     name = models.CharField(max_length=100)
#     description = models.TextField(blank=True)

#     def __str__(self):
#         return self.name

# class Entry(models.Model):
#     blog = models.ForeignKey(Blog, on_delete=models.CASCADE, related_name='entries')
#     # ^^^ This is the key: Forward ForeignKey from Entry to Blog (many Entries point to one Blog)
#     title = models.CharField(max_length=200)
#     content = models.TextField()

#     def __str__(self):
#         return self.title

# Query 1: Hits the database to fetch the Entry (SELECT * FROM entry WHERE id=5)
# e = Entry.objects.get(id=5)

# Query 2: Hits the database again to fetch the related Blog (SELECT * FROM blog WHERE id=e.blog_id)
# b = e.blog
# print(b.name)  # e.g., "My Tech Blog"

# select_related
## Single query: Hits the database with a JOIN (SELECT entry.*, blog.* FROM entry LEFT JOIN blog ON entry.blog_id = blog.id WHERE entry.id=5)
#   e = Entry.objects.select_related('blog').get(id=5)

# No extra query: e.blog was already fetched and cached in memory
# b = e.blog
# print(b.name)  # e.g., "My Tech Blog"


####### SELECT RELATED ONLY WORKS WITH FORWARD RELATIONSHIPS #######
####### WHEN YOU KNOW THE MANY SIDE AND WANT TO QUERY THE ONE SIDE ########
#
# PREFETCH_RELATED
#
# 99% of the time, you start with the "one" side (like a Subcategory) and want to get the "many" side 
# (all its Query objects).

# You cannot use select_related() here.
# You must use prefetch_related() — and it's actually better for this direction

# This is the correct and optimals to get all the chosen subcategory instances and their related queries
# subcategory = Subcategory.objects.prefetch_related('subcategory_queries').get(id=5)
# OR
# subcategory = Subcategory.objects.get(id=5).prefetch_related('subcategory_queries')
# subcategory_set = Subcategory.objects.filter(id__in = subcategory_choices).prefetch_related('subcategory_queries')
# 
# This hits the database ONCE then all queries can be done as normal from the cached results
# for subcat in subcategory_set:
#     print(f"{subcat.name} has {subcat.subcategory_queries.count()} queries")
#     for query in subcat.subcategory_queries.all():
#         print("  →", query.query_string)


# Now this line hits ZERO extra database queries
# queries = subcategory.subcategory_queries.all()

# for q in queries:
#     print(q.query_string)


# Summary: The Rule You Can Live ByDirection

# Many → One (forward)  ForeignKey / OneToOne    select_related('foreignkey_field')   Query.objects.select_related('subcategory_fk')

# One → Many (reverse)  Reverse ForeignKey       prefetch_related('related_name')     Subcategory.objects.prefetch_related('queries')

# Many  Many            ManyToManyField          prefetch_related('field_name')       Subcategory.objects.prefetch_related('tags')


# eg Reverse Lookup (Have 'One' side and want 'Many' side) Have One Subcategory and want its many queries

# id_list = [1,2,3,4,5]
# subcategory_set = (
#     Subcategory.objects.filter(pk__in=id_list)
#     .prefetch_related("subcategory_queries")   # ← magic happens here
# )

# This returns a QuerySet of Subcategory objects (only the ones the user picked), and Django has already:Fetched all those subcategories in one query.
# Fetched ALL related Query objects for every one of them in one additional query (thanks to prefetch_related).

# Then you can safely pass that QuerySet to any function:

# process_subcategories(subcategory_set)   # ← totally fine

# def process_subcategories(subcategory_set):
#     for sub in subcategory_set:
#         print(f"Subcategory: {sub.name}")

#         # This loop does NOT hit the database again!
#         for q in sub.subcategory_queries.all():   # subcategory_queries acts as a query set for all the queries for that subcategory
#             print(f"  → {q.query_string}")

# Result: only 2 database queries total, no matter if the user picked 1 subcategory or 20



#==============================================================================================================
#===============================================================================================================




# def get_fake_api(request):   
#     try:
#         # open fake_api_json and load json
#         test_images_json = os.path.join(settings.DOODLE_TEST, "test_images.json")
#         test_images_dict = {}
#         with open(test_images_json, "r") as f:
#             test_images_dict = json.load(f)
#         f.close()
#     except Exception as err:
#         return JsonResponse({"error":f"Error loading test_images.json {err}"}, status=500)
    
#     # unpack data
#     message = test_images_dict["message"]
#     image_list = test_images_dict["image_list"]
#     total_hits = test_images_dict["total_hits"]
    
#     # practice_settings = get_default_practice_settings() # returns a list of dicts where each dict is a json-like objects 
    
#     # return fake api image_set
#     return JsonResponse({
#         "message":message,
#         "image_list":image_list,
#         "total_hits":total_hits}, status=200)





# ###############################################
# #
# # get_default_practice_drill
# # used in pre-release
# # 
# # drill id = 104 (30 min warmup)
# #
# ################################################
# def get_default_practice_settings():

#     # Get Drill data
#     try:
#         drill_instance = Drill.objects.get(id = 104) # filter() returns querySet needed to run values()
#     except ObjectDoesNotExist as err:
#         print(f"Practice Time ObjectDoesNotExist {err}")
#         return False        
#     except Exception as err:
#         print(f"Practice Time Error {err}")
#         return False
#     #serialize data for sending  over json
#     drill = {"duration":drill_instance.duration_secs, "description":drill_instance.description}


#     try:
#         step_queryset = Step.objects.filter(drill_fk = drill_instance).order_by("step_order")
#     except Exception as err:
#         print(f"Step Error {err}")
#         return False
#     step_list = list(step_queryset.values(
#         "num_pics", "step_order", "display_time"
#     ))
#     #print(step_list)
#     # [{'num_pics': 8, 'step_order': 1, 'display_time': 30}, ...]
    
    
    
#     practice_settings = {
#         "drill_dict"  : drill,
#         "step_list" : step_list 
#     }
#     return practice_settings




# The Client Caches GET responses and this is normally a good thing as it prevents refetching from the same endpoint unecessarily
# For when you need to tell the browser not to cache the response
# def prevent_caching_data(request):
#     response = JsonResponse({"message": "get_practice_data"}, status=201)
#     response["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
#     response["Pragma"] = "no-cache"
#     return response





# def get_test(request):
#     print("######### get_test ########")
    
#     if not request.method == "GET":
#         return JsonResponse({"error":"request must be GET"}, status=400)
        
#     return JsonResponse({"message":"get_test"}, status=201)



# SAndbox test function for retriing draw practice data
# def get_practice_data(request):
#     print("######### get_practice_data ########")
#     time.sleep(0.25)
#     if not request.method == "GET":
#         return JsonResponse({"error":"request must be GET"}, status=400)
        
#     # https://docs.djangoproject.com/en/5.2/ref/models/querysets/#values
#     # .values returns a query set of dicts for each instance (defaults to objects.all())
#     # list() iterates over the query set and evaluates it. Each dict get added to a standard python list
#     categories = list(Category.objects.values("id", "name", "description", "icon"))
#     subcategories = list(Subcategory.objects.values("id", "name", "description", "icon"))
#     music_list = list(Music.objects.values("id", "name", "description", "music_file"))

#     # .value() only returns relative path for ImageField so Build MEDIA_URL-relative paths
#     for category in categories:
#         # pops the "icon" item from the dict and returns its value. value joined with media url and assigned to c["media_url"]
#         category["image_url"] = urljoin(settings.MEDIA_URL, category.pop("icon") or "")

#     for sub in subcategories:
#         sub["image_url"] = urljoin(settings.MEDIA_URL, sub.pop("icon") or "")
        

#     # musix TODO 
#     for track in music_list:
#         track["music_file_url"] = urljoin(settings.MEDIA_URL, track.pop("music_file") or "")

#     return JsonResponse({
#         "category_payload"   : categories,
#         "subcategory_payload": subcategories,
#         "drill_payload"       : drills,
#         "music_payload"      : music_list
#     }, status=201)



