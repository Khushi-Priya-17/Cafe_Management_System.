from django.urls import path
from . import views

urlpatterns = [
    path('', views.order_list, name='order_list'),
    path('new/', views.order_create, name='order_create'),
    path('<int:pk>/', views.order_detail, name='order_detail'),
    path('<int:pk>/status/', views.order_update_status, name='order_update_status'),
    path('<int:pk>/pay/', views.order_payment, name='order_payment'),
    path('<int:pk>/receipt/', views.order_receipt, name='order_receipt'),
    path('<int:pk>/delete/', views.order_delete, name='order_delete'),
]
