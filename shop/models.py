
from django.db import models

# Create your models here.
class Product(models.Model):
    p_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=100,default='')
    price = models.FloatField(default=0)
    subcategory = models.CharField(max_length=100,default='')
    desc = models.TextField()
    pub_date = models.DateField(default='')
    image = models.ImageField(upload_to='images',default = "")

    def __str__(self):
        return self.name

class Contact(models.Model):
    p_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    email = models.CharField(max_length=100,default='')
    phone = models.CharField(max_length=15,default='')
    message = models.TextField(max_length=500,default='')

    def __str__(self):
        return self.name

class Order(models.Model):
    p_id = models.AutoField(primary_key=True)
    item_json = models.CharField(max_length=500,default='')
    amount = models.IntegerField(default=0)
    name = models.CharField(max_length=100)
    email = models.CharField(max_length=100,default='')
    address = models.CharField(max_length=15,default='')
    city = models.CharField(max_length=100,default='')
    state = models.CharField(max_length=100,default='')
    zipcode = models.CharField(max_length=100,default='')
    phone = models.CharField(max_length=15,default='')

    def __str__(self):
        return self.name

class OrderUpdate(models.Model):
    update_id = models.AutoField(primary_key=True)
    order_id = models.IntegerField()
    update_desc = models.CharField(max_length=500,default='')
    timestamp = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.update_desc[:7] + '...'
