from django.urls import path
from . import views

urlpatterns = [
    path('', views.menu_list, name='menu_list'),
    path('items/add/', views.menu_item_create, name='menu_item_create'),
    path('items/<int:pk>/edit/', views.menu_item_edit, name='menu_item_edit'),
    path('items/<int:pk>/delete/', views.menu_item_delete, name='menu_item_delete'),
    path('items/<int:pk>/toggle/', views.menu_item_toggle, name='menu_item_toggle'),
    path('categories/', views.category_list, name='category_list'),
    path('categories/add/', views.category_create, name='category_create'),
    path('categories/<int:pk>/edit/', views.category_edit, name='category_edit'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),
]
