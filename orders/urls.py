from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('create/', views.create_order, name='create_order'),
    path('list/', views.order_list, name='order_list'),
    path('<int:pk>/', views.order_detail, name='order_detail'),
    path('<int:pk>/kitchen-ticket/', views.kitchen_ticket, name='kitchen_ticket'),
    path('<int:pk>/receipt/', views.print_receipt, name='receipt'),
]
