from datetime import date

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import F, Q, Sum
from django.db.models.functions import TruncMonth
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DetailView, ListView, TemplateView

from .forms import StockMovementForm
from .models import Category, Product, StockMovement


def last_6_months():
    """Return the last 6 (year, month) pairs, oldest first."""
    today = timezone.localdate()
    year, month = today.year, today.month
    months = []
    for _ in range(6):
        months.append((year, month))
        month -= 1
        if month == 0:
            month, year = 12, year - 1
    return list(reversed(months))


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'inventory/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.localdate()

        context['total_products'] = Product.objects.count()
        context['total_stock'] = (
            Product.objects.aggregate(total=Sum('stock'))['total'] or 0
        )
        context['low_stock_count'] = Product.objects.filter(
            stock__lte=F('min_stock')
        ).count()
        context['low_stock_products'] = Product.objects.filter(
            stock__lte=F('min_stock')
        ).order_by('stock')[:5]

        today_movements = StockMovement.objects.filter(
            created_at__date=today
        )
        context['today_count'] = today_movements.count()
        context['today_in'] = (
            today_movements.filter(movement_type='IN')
            .aggregate(total=Sum('quantity'))['total'] or 0
        )
        context['today_out'] = (
            today_movements.filter(movement_type='OUT')
            .aggregate(total=Sum('quantity'))['total'] or 0
        )
        context['recent_movements'] = (
            StockMovement.objects.select_related('product')
            .order_by('-created_at')[:5]
        )

        # Step 15: monthly chart data (last 6 months, IN vs OUT)
        months = last_6_months()
        labels = [date(y, m, 1).strftime('%b') for y, m in months]
        totals = {(y, m): {'IN': 0, 'OUT': 0} for y, m in months}
        monthly = (
            StockMovement.objects
            .annotate(month=TruncMonth('created_at'))
            .values('month', 'movement_type')
            .annotate(total=Sum('quantity'))
        )
        for row in monthly:
            key = (row['month'].year, row['month'].month)
            if key in totals:
                totals[key][row['movement_type']] = row['total']
        context['chart_data'] = {
            'labels': labels,
            'in_data': [totals[key]['IN'] for key in months],
            'out_data': [totals[key]['OUT'] for key in months],
        }
        return context


class ProductListView(LoginRequiredMixin, ListView):
    model = Product
    template_name = 'inventory/product_list.html'
    context_object_name = 'products'

    def get_queryset(self):
        queryset = Product.objects.select_related('category').order_by('code')
        category = self.request.GET.get('category', '')
        if category:
            queryset = queryset.filter(category_id=category)
        q = self.request.GET.get('q', '').strip()
        if q:
            queryset = queryset.filter(
                Q(name__icontains=q)
                | Q(code__icontains=q)
                | Q(brand__icontains=q)
                | Q(car_model__icontains=q)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['q'] = self.request.GET.get('q', '')
        context['categories'] = Category.objects.all()
        context['selected_category'] = self.request.GET.get('category', '')
        return context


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


class LowStockListView(LoginRequiredMixin, ListView):
    model = Product
    template_name = 'inventory/alerts.html'
    context_object_name = 'products'

    def get_queryset(self):
        return (
            Product.objects.select_related('category')
            .filter(stock__lte=F('min_stock'))
            .order_by('stock')
        )


# --- AI Chatbot ---
import json
import os

import requests
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST


@login_required
def chatbot_page(request):
    return render(request, 'inventory/chatbot.html')


@login_required
@require_POST
def chatbot_ask(request):
    data = json.loads(request.body)
    question = data.get('message', '').strip()
    if not question:
        return JsonResponse({'reply': 'Please write a question.'})

    products = Product.objects.all()
    stock_info = "\n".join(
        f"- {p.name} ({p.brand} {p.car_model}): stock {p.stock} {p.unit}, price {p.price} yen"
        for p in products
    )
    prompt = (
        "You are AutoStock assistant. Answer shortly using this stock data:\n"
        f"{stock_info}\n\nUser question: {question}"
    )

    api_key = os.environ.get('GEMINI_API_KEY')
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
    try:
        r = requests.post(url, headers={'x-goog-api-key': api_key}, json={
            "contents": [{"parts": [{"text": prompt}]}]
        }, timeout=30)
        print('GEMINI:', r.status_code, r.text[:200])
        reply = r.json()['candidates'][0]['content']['parts'][0]['text']
    except Exception as e:
        print('GEMINI ERROR:', e)
        reply = 'Sorry, AI is not available right now. Please try again.'
    return JsonResponse({'reply': reply})
