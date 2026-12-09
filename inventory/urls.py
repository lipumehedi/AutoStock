from django.contrib.auth import views as auth_views
from django.urls import path

from .views import (
    ProductCreateView,
    ProductDetailView,
    ProductListView,
    StockMovementCreateView,
    StockMovementListView,
)

app_name = 'inventory'

urlpatterns = [
    path(
        'login/',
        auth_views.LoginView.as_view(template_name='inventory/login.html'),
        name='login',
    ),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('products/', ProductListView.as_view(), name='product_list'),
    path('products/add/', ProductCreateView.as_view(), name='product_add'),
    path('products/<int:pk>/', ProductDetailView.as_view(), name='product_detail'),
    path('movements/', StockMovementListView.as_view(), name='movement_list'),
    path('movements/add/', StockMovementCreateView.as_view(), name='movement_add'),
]
