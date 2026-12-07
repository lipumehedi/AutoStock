from django.urls import path

from .views import ProductCreateView, ProductListView

app_name = 'inventory'

urlpatterns = [
    path('products/', ProductListView.as_view(), name='product_list'),
    path('products/add/', ProductCreateView.as_view(), name='product_add'),
]
