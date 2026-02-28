from django.db import models

# Create your models here.
from django.db import models


from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import URLValidator

from django.db.models import Q, Deferrable, UniqueConstraint
from django.db.models.signals import pre_delete, post_delete, pre_save, post_save
from django.dispatch.dispatcher import receiver
from datetime import datetime, timedelta # use for caching calculations
from django.utils import timezone


from django.conf import settings
import os, random


# Create your models here.


# Custom User (fields added to the Django user model)
class User(AbstractUser):
    #  For Authentication
    # Has One to One relation with Profile
    # Default Django User Model
    # username            = models.CharField(max_length=150, unique=True)
    # first_name          = models.CharField(null=False, blank=False, max_length=16)
    # last_name           = models.CharField(null=False, blank=False, max_length=16)
    # email               = models.EmailField(max_length=254, unique=False, null=True, blank=True)
    # password            = models.CharField(max_length=128)
    # is_superuser        = models.BooleanField(default=False)
    # is_staff            = models.BooleanField(defalr=False)
    # Note: over writing these means writing a custom create_uer() method
    
    user_type         = models.CharField(max_length=16) # guest | fren | boss
    max_subcategories = models.IntegerField(default=3)
    max_queries       = models.IntegerField(default=6)
    
    def save(self, *args, **kwargs):
        # Always enforce boss limits if is_superuser is True
        if self.is_superuser:
            self.user_type = 'boss'
            self.max_subcategories = 10
            self.max_queries = 5
        elif self.user_type == 'fren':  # normal registered user
            self.max_subcategories = 3  # maximum number of subcategories that can be selected
            self.max_queries = 2        # number of queries run for a single subcategory
        elif self.user_type == 'guest':
            self.max_subcategories = 1
            self.max_queries = 2

        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.pk}, {self.username}, {self.email}"

# There is a One To One relationship between Profile and User
class Profile(models.Model):
    # User
    id                  = models.AutoField(primary_key=True, db_index=True)
    user_121            = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    # Note: Here on_delete refers to what happen if the User instance is deleted. CASCADE means delete the Profile too
    
    # images
    banner              = models.ImageField(null=True, blank=True, default="defaults/default_banner.jpg", upload_to="user_banner")
    avatar              = models.ImageField(null=True, blank=True, default="defaults/default_avatar.jpg", upload_to="user_avatar")

    # delivery
    notes               = models.TextField(blank=True, null=True)
    address_first_line  = models.CharField(null=True, blank=True, max_length=50)
    address_second_line = models.CharField(null=True, blank=True, max_length=50)
    address_postcode    = models.CharField(null=True, blank=True, max_length=50)
    country             = models.CharField(null=True, blank=True, max_length=50)
    
    date_joined         = models.DateTimeField(default=None, null=True)
    website             = models.URLField(null=True, blank=True, max_length=50)

    # mutt magazone subscriber
    is_mutt             = models.BooleanField(default=False)
    # max_subcategories   = models.IntegerField(default = 2) # 5 for Mutt Users
    # max_queries         = models.IntegerField(default = 4) # 10 for Mutt Users


    def __str__(self):
        return f"{self.pk}, {self.user_121.username}, {self.user_121.email}"
  
  
class Gallery(models.Model):
  id          = models.AutoField(primary_key=True, db_index=True)
  name        = models.CharField(max_length=16)
  description = models.TextField(blank=True, null=True)
  icon        = models.ImageField(upload_to='icons/')
  slug        = models.SlugField(unique=True)
  order       = models.IntegerField(default=1) # sequence order of the gallery, first, second or third etc
  is_active   = models.BooleanField(default=True) # Ids the gallery available or not
  
class Artwork(models.Model):
  id            = models.AutoField(primary_key=True, db_index=True)    
  title         = models.CharField(max_length=21)
  description   = models.TextField(blank=True, null=True)
  image         = models.ImageField(upload_to='artworks/')
  gallery_fk    = models.ForeignKey(Gallery, on_delete=models.CASCADE) # In production its best to prevent deletion by using RESTRICT in dev CASCADE
  weight        = models.FloatField() # In Grams and Kilograms
  length        = models.FloatField() # In Meters and centimeters 
  width         = models.FloatField()
  depth         = models.FloatField()
  is_active     = models.BooleanField(default=True) # Is the artwork being shown on the site?
  
  def size_to_imperial(metric_size):
      # return metric size converted to imperial feet and inches
      pass
  
  def weight_to_imperial(metric_weight):
      # return metric weight to imperial Lbs and ounces
      pass
  
  
  
# Product Model contains everything that is for sale, Originals, Prints and Merch
class Product(models.Model):
  PRODUCT_TYPES = [
    ("original", "Original Artwork"),
    ("print", "Art Print"),
    ("merch", "Merchandise"),
    ("digital", "Digital Download"),
  ]
  NOW = timezone.now()
  
  id            = models.AutoField(primary_key=True, db_index=True)    
  artwork_fk    = models.ForeignKey(Artwork, on_delete=models.SET_NULL, null=True) # If the artwork is deleted the products related to it - mugs, tees, phone cases still remain. In practice an artwork will probably not be deleted unless its total shite haha
  name          = models.CharField(max_length=21)
  material      = models.CharField(max_length=21)
  category      = models.CharField(max_length=24, choices=PRODUCT_TYPES)
  slug          = models.SlugField(unique=True)
  description   = models.TextField(blank=True, null=True)
  image         = models.ImageField(upload_to='products/', null=True) # Artwork images are stored in the Artwork table, only Merch Images are stored here
  date_listed   = models.DateTimeField(default=NOW, null=True)

  
class Variant(models.Model):

  id             = models.AutoField(primary_key=True, db_index=True)    
  product_fk     = models.ForeignKey(Product, on_delete=models.SET_NULL)
  variant_name   = models.CharField(max_length=21)
  description    = models.TextField(blank=True, null=True)
  material       = models.CharField(max_length=21)
  variant_price  = models.DecimalField(max_digits=8, decimal_places=2, default=None, null=True) # Never use floats for money. Rounding errors break totals
  is_shippable   = models.BooleanField(default=False) # Is this a digital download, or is it physically shipped
  weight         = models.FloatField(null=True, blank=True) # In Grams and Kilograms
  length         = models.FloatField(null=True, blank=True) # In Meters and centimeters 
  width          = models.FloatField(null=True, blank=True)
  depth          = models.FloatField(null=True, blank=True)
  is_active      = models.BooleanField(default=True) # Is the artwork visible on site?
  is_available   = models.BooleanField(default=True) # Is this variant available or not, (eg original, visible on site but sold)
  date_listed    = models.DateTimeField(default=timezone.now, null=True)
   
  
class Basket(models.Model):
    pass
      
class Order(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("paid", "Paid"),
        ("fulfilled", "Fulfilled"),
        ("cancelled", "Cancelled"),
        ("refunded", "Refunded"),
    ]

    basket_fk = models.ForeignKey(
        Basket,
        null=True,
        on_delete=models.SET_NULL
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    shipping_cost = models.DecimalField(max_digits=8, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)

    created_at = models.DateTimeField(auto_now_add=True)
    
    
    
class OrderItem(models.Model):
    variant_fk   = models.ForeignKey(Variant, on_delete=models.SET_NULL) # This is a historical snapshot of an order and shouldnt be deleted
    order_fk     = models.ForeignKey(Order, on_delete=models.SET_NULL, related_name="items")
    quantity     = models.PositiveIntegerField(default=1)
    
    # SNAPSHOT DATA 
    # - This is to ensure that changes to the foreign_key instance of variant dont alter the value of the order
    # - If the Variant price increases from £40 - $50 the order item price retains the price that it was when it was ordered
    variant_name = models.CharField(max_length=255)
    unit_price   = models.DecimalField(max_digits=8, decimal_places=2)
    total_price  = models.DecimalField(max_digits=10, decimal_places=2)
    
    
  
      