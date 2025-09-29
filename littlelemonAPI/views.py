from django.shortcuts import render,get_object_or_404
from rest_framework import generics ,status
from .models import MenuItems, Categorys,Cart,Order,OrderItem
from .serializers import MenuItemSerializer,CategorySerializer, OrderSerializer,UserSerializer,CartSerializer,OrderItemSerializer
from rest_framework.response import Response
from rest_framework.decorators import api_view,renderer_classes , permission_classes,throttle_classes
from django.core.paginator import Paginator,EmptyPage
from rest_framework.permissions import IsAuthenticated,IsAdminUser
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle 
from .throttles import TenCallsPerMinute
from django.contrib.auth.models import User,Group
"""
class CategoryView(generics.ListCreateAPIView):
    queryset = Categorys.objects.all()
    
    serializer_class =CategorySerializer

class SingleCategoryView(generics.RetrieveUpdateAPIView,generics.DestroyAPIView):
    queryset = Categorys.objects.all()
    serializer_class =CategorySerializer

class MenuItemsView(generics.ListCreateAPIView):
    queryset = MenuItems.objects.select_related('Category').all()
    serializer_class =MenuItemSerializer
    ordering_fields=['price','inventory']
    filterset_fields=['price','inventory']
    search_fields=['title','Categorys__title']

class SingleMenuItemsView(generics.RetrieveUpdateAPIView,generics.DestroyAPIView):
    queryset = MenuItems.objects.all()
    serializer_class =MenuItemSerializer
"""
@api_view(['GET','POST','PUT','DELETE','PATCH'])
def menu_items(request):
    if request.method == 'GET':
        items = MenuItems.objects.select_related('Category').all()
        category_name = request.query_params.get('Category')
        to_price = request.query_params.get('to_price')
        search= request.query_params.get('search')
        ordering =request.query_params.get('ordering')
        perpage=request.query_params.get('perpage',default=2)
        page=request.query_params.get('page',default=1)
        if category_name:
            items=items.filter(Categorys__title=category_name)
        if to_price:
            items=items.filter(price__lte=to_price)
        if search:
            items=items.filter(title__contains=search)
        if ordering:
            ordering_fields= ordering.spilt(",")
            items=items.order_by(*ordering_fields)

        paginator=Paginator(items,per_page=perpage)
        try:
            items=paginator.page(number=page)
        except EmptyPage:
            items=[]
        serialized_item = MenuItemSerializer(items, many=True)
        return Response(serialized_item.data)
    elif request.method in ['POST','PUT','DELETE','PATCH']:
        if request.user.groups.filter(name='Manager').exists():
           serialized_item =MenuItemSerializer(data=request.data)
           serialized_item.is_valid(raise_exception=True)
           serialized_item.save()
           return Response(serialized_item.validated_data,status.HTTP_201_CREATED)
        else :
           return Response({"message":"youare not authorized "},403)
        

@api_view(['GET','PUT','DELETE','PATCH'])
def single_item(request, pk):
    if request.method=='GET':
       item = get_object_or_404(MenuItems,id=pk)
       serialized_item = MenuItemSerializer(item)
       return Response(serialized_item.data)
    
    elif request.method == 'PUT':
        if request.user.groups.filter(name='Manager').exists():
           item=get_object_or_404( MenuItems ,id=pk)
           serialized_item =MenuItemSerializer(item,data=request.data)
           serialized_item.is_valid(raise_exception=True)
           serialized_item.save()
           return Response(serialized_item.validated_data,status.HTTP_201_CREATED)
        else:
            return Response({"message":"youare not authorized "},403)
        
    elif request.method == 'PATCH':
        if request.user.groups.filter(name='Manager').exists():
           item=get_object_or_404( MenuItems ,id=pk)
           serialized_item =MenuItemSerializer(item,data=request.data,partial=True)
           serialized_item.is_valid(raise_exception=True)
           serialized_item.save()
           return Response(serialized_item.validated_data,status.HTTP_201_CREATED)
        else:
            return Response({"message":"youare not authorized "},403)
        
    elif request.method =='DELETE':
      if request.user.groups.filter(name='Manager').exists():
        item=get_object_or_404( MenuItems ,id=pk)
        item.delete()
        return Response({"message":"ok "},status=status.HTTP_204_NO_CONTENT)
      else:
            return Response({"message":"youare not authorized "},status=status.HTTP_405_METHOD_NOT_ALLOWED)
        

@api_view(['GET','DELETE','PUT','PATCH','POST'])
@permission_classes([IsAuthenticated])
def cart(request):
    if request.user.groups.filter(name='Customer').exists():
       user =request.user
       carts=Cart.objects.filter(user=user).all()
       serialized_item = CartSerializer(carts,many=True)
       
       if request.method == 'GET':
           return Response(serialized_item.data)
       elif request.method == 'POST':
             """serialized_item =CartSerializer(data=request.data)
             serialized_item.is_valid(raise_exception=True)
             serialized_item.save()
             return Response({"message":"ok"},status.HTTP_201_CREATED)"""
             menu_item_id = request.data.get('menuitem')
             quantity = request.data.get('quantity', 1)  # Default to 1 if not specified
             try: quantity = int(quantity)
             except ValueError:
               return Response({"error": "Quantity must be an integer."}, status=status.HTTP_400_BAD_REQUEST)

             try:
                menu_item = MenuItems.objects.get(id=menu_item_id)
             except MenuItems.DoesNotExist:
                return Response({"error": "Menu item not found."}, status=status.HTTP_404_NOT_FOUND)

             # Create or update the cart item
             cart_item, created = Cart.objects.get_or_create(
                  user=user,
                  menuitem=menu_item,
                  unit_price=request.data.get('unit_price'),
                  price=request.data.get('price'),
                  quantity = request.data.get('quantity', 1)
                 )

             if not created:
            # If the item already exists, update the quantity
               cart_item.quantity += quantity
               cart_item.save()

               return Response(CartSerializer(cart_item).data, status=status.HTTP_201_CREATED)

       elif request.method == 'DELETE':
              Cart.objects.filter(user=user).delete()
              return Response({'message': 'All cart items deleted.'}, status=status.HTTP_204_NO_CONTENT)
       
    else:return Response({"message":"youare not authorized "},status.HTTP_405_METHOD_NOT_ALLOWED)


@api_view(['GET','DELETE','PUT','PATCH','POST'])
@permission_classes([IsAuthenticated])
def orders(request,):
    user = request.user

    if request.method == 'GET':
        if request.user.groups.filter(name='Customer').exists():
           orders = Order.objects.filter(user=request.user)  # Customers see their own orders
        elif request.user.groups.filter(name='Manager').exists():
           orders = Order.objects.all()  # Managers see all orders
        elif request.user.groups.filter(name='Delivery crew').exists():
           orders = Order.objects.filter(delivery_crew=request.user)
        else:
          return Response({"error": "You do not have permission to view orders."}, status=status.HTTP_403_FORBIDDEN)

        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)


    elif request.method == 'POST':
        # Create a new order from cart items
        cart_items = Cart.objects.filter(user=user)
        if not cart_items.exists():
            return Response({"error": "Cart is empty."}, status=status.HTTP_400_BAD_REQUEST)
        order_total = sum(cart_item.menuitem.price * cart_item.quantity for cart_item in cart_items)

        order = Order.objects.create(user=user,total=order_total)
        for cart_item in cart_items:
            OrderItem.objects.create(order=order, menuitem=cart_item.menuitem, quantity=cart_item.quantity, unit_price=cart_item.unit_price,price=cart_item.price)
            #order.total += cart_item.price
        # Clear the cart for the user
        cart_items.delete()

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    
    elif request.method == 'DELETE':
        order_id = request.data.get('order_id')
        try:
            order = Order.objects.get(id=order_id, user=user)
            order.delete()
            return Response({"message": "Order deleted."}, status=status.HTTP_204_NO_CONTENT)
        except Order.DoesNotExist:
            return Response({"error": "Order not found."}, status=status.HTTP_404_NOT_FOUND)

    return Response({"error": "Method not allowed."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)

@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def order_detail_view(request, order_id):
    try:
        order = Order.objects.get(id=order_id, user=request.user)  # Ensure the user owns the order
    except Order.DoesNotExist:
        return Response({"error": "Order not found."}, status=status.HTTP_404_NOT_FOUND)
    if request.user.groups.filter(name='Customer').exists() and order.user != request.user:
        return Response({"error": "You do not have permission to access this order."}, status=status.HTTP_403_FORBIDDEN)

    if request.user.groups.filter(name='Delivery crew').exists() and order.delivery_crew != request.user:
        return Response({"error": "You do not have permission to access this order."}, status=status.HTTP_403_FORBIDDEN)
    
    if request.method == 'GET':
        serializer = OrderSerializer(order)
        return Response(serializer.data)

    elif request.method == 'PUT':
        if request.user.groups.filter(name='Manager').exists():  # Managers can update any order
            serializer = OrderSerializer(order, data=request.data)
        else:  # Customers can update their own orders only
            serializer = OrderSerializer(order, data=request.data, partial=False)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'PATCH':
        if request.user.groups.filter(name='Manager').exists(): # Managers can partially update any order
            serializer = OrderSerializer(order, data=request.data, partial=True)
        else:  # Customers can only partially update their own orders
            serializer = OrderSerializer(order, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    
    elif request.method == 'DELETE':
      if request.user.groups.filter(name='Customer').exists() and order.user != request.user:
            return Response({"error": "You do not have permission to delete this order."}, status=status.HTTP_403_FORBIDDEN)

      order.delete()
      return Response({"message": "Order deleted."}, status=status.HTTP_204_NO_CONTENT)

    return Response({"error": "Method not allowed."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)

@api_view()
@permission_classes([IsAuthenticated])
@throttle_classes([AnonRateThrottle])
def throttle_check(request):
    return Response({" successful"})

@api_view()
@permission_classes([IsAuthenticated])
@throttle_classes([TenCallsPerMinute])
def throttle_check_auth(request):
    return Response({"message":" message for the logged in users only"})



@api_view(['GET','DELETE','PUT','PATCH','POST'])
@permission_classes([IsAuthenticated])
def managers(request):
  if request.user.groups.filter(name='Manager').exists():
    users=User.objects.filter(groups__name='Manager')
    serializer=UserSerializer(users,many=True)
    if request.method == 'GET':
            
            return Response({"data":serializer.data})
    
    username =request.data['username']
    managers=Group.objects.get(name="Manager")
    if username:
        user =get_object_or_404(User,username=username)         
        if request.method=='POST':
            managers.user_set.add(user)
            return Response({"message":"ok"},status.HTTP_201_CREATED)
        elif request.method =='DELETE':
            if user in users:
              managers.user_set.remove(user)
              return Response({"message":"ok"},status.HTTP_200_OK)
            else : return Response({"message":"error"},status.HTTP_404_NOT_FOUND)
        else: return Response({"message":"error"})
        
    return Response({"message":"error"},status.HTTP_400_BAD_REQUEST)
  else:return Response({"message":"youare not authorized "},status=status.HTTP_405_METHOD_NOT_ALLOWED)

@api_view(['GET','DELETE','PUT','PATCH','POST'])
@permission_classes([IsAuthenticated])
def delivery_crew(request):
  if request.user.groups.filter(name='Manager').exists():
    users=User.objects.filter(groups__name='Delivery crew')
    serializer=UserSerializer(users,many=True)
    if request.method == 'GET':      
            return Response({"data":serializer.data})
    username =request.data['username']
    if username:
        delivery_crew=Group.objects.get(name="Delivery crew")
        user =get_object_or_404(User,username=username)      
        if request.method=='POST':
            delivery_crew.user_set.add(user)
            return Response({"message":"ok"},status.HTTP_201_CREATED)
        elif request.method =='DELETE':
            if user in users:
               delivery_crew.user_set.remove(user)
               return Response({"message":"ok"},status.HTTP_200_OK)
            else:return Response({"message":"error"},status.HTTP_404_NOT_FOUND)
        else: return Response({"message":"error"})
        
    return Response({"message":"error"},status.HTTP_400_BAD_REQUEST)
  else:return Response({"message":"youare not authorized "},status=status.HTTP_405_METHOD_NOT_ALLOWED)
