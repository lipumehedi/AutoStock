from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView

from .forms import StockMovementForm
from .models import Product, StockMovement


class ProductListView(LoginRequiredMixin, ListView):
    model = Product
    template_name = 'inventory/product_list.html'
    context_object_name = 'products'

    def get_queryset(self):
        return Product.objects.select_related('category').order_by('code')


class ProductCreateView(LoginRequiredMixin, CreateView):
    model = Product
    fields = [
        'name', 'code', 'category', 'brand', 'car_model',
        'unit', 'stock', 'min_stock', 'price',
    ]
    template_name = 'inventory/product_form.html'
    success_url = reverse_lazy('inventory:product_list')


class ProductDetailView(LoginRequiredMixin, DetailView):
    model = Product
    template_name = 'inventory/product_detail.html'
    context_object_name = 'product'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['movements'] = (
            self.object.movements.order_by('-created_at')
        )
        return context


class StockMovementCreateView(LoginRequiredMixin, CreateView):
    model = StockMovement
    form_class = StockMovementForm
    template_name = 'inventory/movement_form.html'
    success_url = reverse_lazy('inventory:product_list')

    def form_valid(self, form):
        with transaction.atomic():
            movement = form.save(commit=False)
            movement.user = self.request.user
            product = movement.product
            if movement.movement_type == StockMovement.MovementType.IN:
                product.stock += movement.quantity
            else:
                product.stock -= movement.quantity
            product.save()
            movement.save()
        return super().form_valid(form)


class StockMovementListView(LoginRequiredMixin, ListView):
    model = StockMovement
    template_name = 'inventory/movement_list.html'
    context_object_name = 'movements'

    def get_queryset(self):
        return StockMovement.objects.select_related('product').order_by('-created_at')
