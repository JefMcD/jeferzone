
from django.urls import path
from django.urls import re_path
from . import views

app_name = "jeferzone_app"
urlpatterns = [
   # Authenticate views paths remember trailing slash/
    # path ("load_app/", views.load_app, name="load_app"), # route to the React client containing the app.
    #path ("sketchdrawdoodle/", views.app_start, name="sketchdrawdoodle"), # route to the React client containing the app.
    
    path("", views.front_page, name="front_page"), # front_page is a front page, helpful and explanatory for users and readable by webcrawlers for indexing
    path("drawing_practice/", views.app_start, name='drawing_practice'), # start point in production build ie loading app from port 8000 etc
    
    # SEO
    path("robots.txt", views.robots_txt),
    path("sitemap.xml", views.sitemap_xml),
    
    
    # Initializatin when app started by React CLient in development
    path("get_csrf_token/", views.get_csrf_token, name="get_csrf_token"),
    path("initial_data/",   views.initial_data,   name="initial_data"),
    
    # Authentication
    path("login/",   views.signin,  name="login"),
    path("signin/",  views.signin,  name="signin"),
    path("signout/", views.signout, name="signout"),
    path("validate_join_form/", views.validate_join_form, name="validate_join_form"),
    path("create_new_user/",    views.create_new_user,    name="create_new_user"),
    path("request_password_reset/", views.request_password_reset, name="request_password_reset"),
    path("verify_secret_code/", views.verify_secret_code, name="verify_secret_code"),
    path("set_new_password/",   views.set_new_password,   name="set_new_password"),
    
    # User Profile
    path("update_profile/", views.update_profile, name="update_profile"),  


    
    
    # Static Django pages rendered HTML Pages




    # CSRF and Session debug test
    path("check_session/", views.check_session, name="check_session"),

]