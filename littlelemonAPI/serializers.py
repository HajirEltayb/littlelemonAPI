
from rest_framework import serializers
from .models import MenuItems , Categorys ,Cart,Order,OrderItem
from decimal import Decimal
from rest_framework.validators import UniqueValidator
from django.contrib.auth.models import User
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model=User
        fields=['username','password','email']
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Categorys
        fields=['id','slug','title']

class MenuItemSerializer(serializers.ModelSerializer):
  
    price_after_tax =serializers.SerializerMethodField(method_name='calculate_tax')
    Category = CategorySerializer(read_only=True)
    Category_id =serializers.IntegerField(write_only=True)
    class Meta:
        model = MenuItems
        fields =['id','title','price','featured','price_after_tax','Category','Category_id']
        extra_kwargs = {
            'price': {'min_value':2},
            
            'title':{
                'validators':[
                    UniqueValidator(
                        queryset=MenuItems.objects.all()
                    )
                ]
            }
        }

    def calculate_tax(self, product:MenuItems):
        return product.price * Decimal(1.1)
    
class CartSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cart
        fields=['id','menuitem','user','quantity','unit_price','price']

class OrderSerializer(serializers.ModelSerializer):
    
    #total=serializers.SerializerMethodField(method_name='calculate_total')
    class Meta:
        model = Order
        fields=['id','user','delivery_crew','status','total','date']

    """ def calculate_total(self, order=Order,orderitem=Cart):
      orderitems =Cart.objects.filter(user='user')
      for orderitem in orderitems :  
        order.total +=  orderitem.price
        return order.total"""

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields=['id','menuitem','order','quantity','unit_price','price']
