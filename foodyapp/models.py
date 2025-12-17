from django.contrib.auth.models import User
from django.db import models

# Create your models here.
class Category(models.Model):
    cid=models.AutoField(primary_key=True)
    cname=models.CharField(max_length=50)

    def __str__(self):
        return self.cname
    

class Product(models.Model):
    pid=models.AutoField(primary_key=True)
    pname=models.CharField(max_length=50)
    pdis=models.TextField()
    pprice=models.FloatField()
    pimage=models.ImageField(upload_to='product')
    cat=models.ForeignKey(Category,on_delete=models.CASCADE)

    def __str__(self):
        return self.pname


class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    total_amount = models.IntegerField()
    address = models.TextField()
    mobile = models.CharField(max_length=15)
    payment_method = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('Product', on_delete=models.CASCADE)
    price = models.IntegerField()

    def __str__(self):
        return self.product.pname
