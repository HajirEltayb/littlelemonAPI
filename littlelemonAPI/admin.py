from django.contrib import admin
from .models import MenuItems,Categorys,Cart,Order,OrderItem
# Register your models here.
admin.site.register(MenuItems)
admin.site.register(Categorys)
admin.site.register(Cart)
admin.site.register(Order)
admin.site.register(OrderItem)