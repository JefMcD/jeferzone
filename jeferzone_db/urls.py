from django.urls import path
from django.urls import re_path
from . import db_views

app_name = "jeferzone_db"
urlpatterns = [
    # db_admin paths
    path("",             db_views.jeferzone_db,    name="jeferzone_db"),
    path("reset_users",  db_views.reset_users,  name="reset_users"),
    path("reset_su",     db_views.reset_su,     name="reset_su"),
    path("delete_users", db_views.delete_users, name="delete_users"),
    path("reset_profiles",  db_views.reset_profiles,  name="reset_profiles"),
    path("delete_profiles", db_views.delete_profiles, name="delete_profiles"),
    
    path("inactive",     db_views.inactive,     name="inactive"),

]