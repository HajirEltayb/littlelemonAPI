
from django.urls import path

from littlelemonAPI import views
from rest_framework.authtoken.views import obtain_auth_token
urlpatterns = [
    #path('menu-items/',views.MenuItemsView.as_view()),
    #path('menu-items/<int:pk>/',views.SingleMenuItemsView.as_view()),
    #path('category/',views.CategoryView.as_view()),
    #path('category/<int:pk>/',views.SingleCategoryView.as_view()),

    path('menu-items/',views.menu_items),
    path('menu-items/<int:pk>/',views.single_item),
    
    path('throttle-check/',views.throttle_check),
    path('throttle-check-auth/',views.throttle_check_auth),

    path('token/login/',obtain_auth_token),
    
   
    path('groups/manager/users/',views.managers),
    path('groups/manager/users/<int:pk>/',views.managers),
    path('groups/delivery-crew/users/',views.delivery_crew),
    path('groups/delivery-crew/users/<int:pk>/',views.delivery_crew),

    path('cart/menu-items/',views.cart),
    path('orders/',views.orders),
    path('orders/<int:order_id>/',views.order_detail_view),

]