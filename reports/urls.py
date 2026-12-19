from django.urls import path
from . import views

urlpatterns = [
    path('', views.reports_dashboard, name='reports_dashboard'),
    path('api/sales/', views.sales_data_api, name='sales_data_api'),
    path('api/top-items/', views.top_items_api, name='top_items_api'),
    path('api/order-types/', views.order_type_api, name='order_type_api'),
]
