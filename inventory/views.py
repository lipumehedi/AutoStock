from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView

from .models import Product


class ProductListView(ListView):
    model = Product
    template_name = 'inventory/product_list.html'
    context_object_name = 'products'

    def get_queryset(self):
        return Product.objects.select_related('category').order_by('code')


class ProductCreateView(CreateView):
    model = Product
    fields = [
        'name', 'code', 'category', 'brand', 'car_model',
        'unit', 'stock', 'min_stock', 'price',
    ]
    template_name = 'inventory/product_form.html'
    success_url = reverse_lazy('inventory:product_list')
