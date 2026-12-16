import json
import os
from datetime import date
from xml.sax.saxutils import escape

import requests
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.cache import cache
from django.db import transaction
from django.db.models import DecimalField, ExpressionWrapper, F, Q, Sum
from django.db.models.functions import TruncMonth
from django.http import HttpResponse, HttpResponseForbidden, JsonResponse
from django.shortcuts import render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from .forms import StockMovementForm
from .models import Category, Product, StockMovement

# Public demo account (username/password shared in README + portfolio).
# It may look around, use Stock IN/OUT and ask the AI chatbot, but it
# must not add, edit or delete products, so the demo data stays clean
# for the next visitor.
DEMO_USERNAME = 'demo'
DEMO_CHAT_LIMIT_PER_HOUR = 20
DEMO_MOVEMENT_MAX_QUANTITY = 50
DEMO_MOVEMENT_LIMIT_PER_HOUR = 30


def is_demo_user(user):
    return user.is_authenticated and user.username == DEMO_USERNAME


class DemoReadOnlyMixin:
    """Block the public demo account from changing product data."""

    def dispatch(self, request, *args, **kwargs):
        if is_demo_user(request.user):
            return HttpResponseForbidden(
                '<h2>Demo account is read-only</h2>'
                '<p>Product add / edit / delete is disabled for the '
                'public demo account. You can still view products, '
                'use Stock IN/OUT and ask the AI chatbot.</p>'
                '<p><a href="/">Back to Dashboard</a></p>'
            )
        return super().dispatch(request, *args, **kwargs)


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

        # Monthly chart data (last 6 months, IN vs OUT)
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
        if category.isdigit():
            queryset = queryset.filter(category_id=int(category))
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


class ProductCreateView(LoginRequiredMixin, DemoReadOnlyMixin, CreateView):
    model = Product
    fields = [
        'name', 'code', 'category', 'brand', 'car_model',
        'unit', 'stock', 'min_stock', 'cost_price', 'price',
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


class ProductUpdateView(LoginRequiredMixin, DemoReadOnlyMixin, UpdateView):
    model = Product
    fields = [
        'name', 'code', 'category', 'brand', 'car_model',
        'unit', 'min_stock', 'cost_price', 'price',
    ]
    template_name = 'inventory/product_form.html'
    success_url = reverse_lazy('inventory:product_list')


class ProductDeleteView(LoginRequiredMixin, DemoReadOnlyMixin, DeleteView):
    model = Product
    template_name = 'inventory/product_confirm_delete.html'
    success_url = reverse_lazy('inventory:product_list')

class StockMovementCreateView(LoginRequiredMixin, DemoReadOnlyMixin, CreateView):
    model = StockMovement
    form_class = StockMovementForm
    template_name = 'inventory/movement_form.html'
    success_url = reverse_lazy('inventory:product_list')

    def form_valid(self, form):
        # Demo visitors may test IN/OUT, but not with huge quantities
        # that would wreck the demo stock numbers.
        if (
            is_demo_user(self.request.user)
            and form.cleaned_data['quantity'] > DEMO_MOVEMENT_MAX_QUANTITY
        ):
            form.add_error(
                'quantity',
                f'Demo account limit: maximum '
                f'{DEMO_MOVEMENT_MAX_QUANTITY} per movement.',
            )
            return self.form_invalid(form)
        demo_cache_key = None
        if is_demo_user(self.request.user):
            forwarded = self.request.META.get('HTTP_X_FORWARDED_FOR', '')
            ip = forwarded.split(',')[0].strip() or self.request.META.get(
                'REMOTE_ADDR', 'unknown'
            )
            demo_cache_key = f'demo-movement-count-{ip}'
            if cache.get(demo_cache_key, 0) >= DEMO_MOVEMENT_LIMIT_PER_HOUR:
                form.add_error(
                    None,
                    'Demo account limit: too many movements this hour. '
                    'Please try again later.',
                )
                return self.form_invalid(form)
        with transaction.atomic():
            movement = form.save(commit=False)
            movement.user = self.request.user
            # Lock the product row and re-check stock inside the
            # transaction, so simultaneous OUT movements cannot
            # push stock below zero.
            product = Product.objects.select_for_update().get(
                pk=movement.product_id
            )
            if movement.movement_type == StockMovement.MovementType.IN:
                product.stock += movement.quantity
            else:
                if movement.quantity > product.stock:
                    form.add_error(
                        'quantity',
                        f'Not enough stock. {product.code} has only '
                        f'{product.stock} {product.unit} in stock.',
                    )
                    return self.form_invalid(form)
                product.stock -= movement.quantity
            product.save()
            movement.product = product
            movement.save()
        if demo_cache_key:
            cache.set(
                demo_cache_key,
                cache.get(demo_cache_key, 0) + 1,
                timeout=3600,
            )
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


class SalesReportView(LoginRequiredMixin, TemplateView):
    template_name = 'inventory/sales_report.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sales = StockMovement.objects.filter(movement_type='OUT')
        value = ExpressionWrapper(
            F('quantity') * F('product__price'),
            output_field=DecimalField(),
        )
        profit = ExpressionWrapper(
            F('quantity') * (F('product__price') - F('product__cost_price')),
            output_field=DecimalField(),
        )
        context['total_sales_value'] = (
            sales.aggregate(total=Sum(value))['total'] or 0
        )
        context['total_profit'] = (
            sales.aggregate(total=Sum(profit))['total'] or 0
        )
        context['total_items_sold'] = (
            sales.aggregate(total=Sum('quantity'))['total'] or 0
        )
        context['stock_value'] = (
            Product.objects.aggregate(
                total=Sum(ExpressionWrapper(
                    F('stock') * F('price'),
                    output_field=DecimalField(),
                ))
            )['total'] or 0
        )
        context['best_sellers'] = (
            sales.values('product__name', 'product__code', 'product__brand')
            .annotate(
                sold_qty=Sum('quantity'),
                sales_value=Sum(value),
                profit=Sum(profit),
            )
            .order_by('-sold_qty')[:10]
        )
        context['monthly_sales'] = (
            sales.annotate(month=TruncMonth('created_at'))
            .values('month')
            .annotate(
                sold_qty=Sum('quantity'),
                sales_value=Sum(value),
                profit=Sum(profit),
            )
            .order_by('-month')
        )
        return context


# --- AI Chatbot ---
@login_required
def chatbot_page(request):
    return render(request, 'inventory/chatbot.html')


@login_required
@require_POST
def chatbot_ask(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'reply': 'Invalid request.'}, status=400)
    if not isinstance(data, dict):
        return JsonResponse({'reply': 'Invalid request.'}, status=400)
    message = data.get('message', '')
    question = message.strip()[:500] if isinstance(message, str) else ''
    if not question:
        return JsonResponse({'reply': 'Please write a question.'})

    # The demo password is public, so limit demo chatbot use per IP.
    # This protects the Gemini free-tier quota from spam.
    if is_demo_user(request.user):
        forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '')
        ip = forwarded.split(',')[0].strip() or request.META.get(
            'REMOTE_ADDR', 'unknown'
        )
        cache_key = f'demo-chat-count-{ip}'
        count = cache.get(cache_key, 0)
        if count >= DEMO_CHAT_LIMIT_PER_HOUR:
            return JsonResponse({
                'reply': 'Demo chat limit reached. '
                         'Please try again after one hour.'
            })
        cache.set(cache_key, count + 1, timeout=3600)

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
        reply = r.json()['candidates'][0]['content']['parts'][0]['text']
    except Exception:
        reply = 'Sorry, AI is not available right now. Please try again.'
    return JsonResponse({'reply': reply})


# --- PDF Stock Report ---
@login_required
def stock_report_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = (
        'attachment; filename="autostock_stock_report.pdf"'
    )

    doc = SimpleDocTemplate(
        response,
        pagesize=landscape(A4),
        leftMargin=12 * mm,
        rightMargin=12 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
    )
    styles = getSampleStyleSheet()
    cell = styles['Normal']
    cell.fontSize = 9
    cell.leading = 11

    elements = [
        Paragraph('AutoStock - Stock Report', styles['Title']),
        Paragraph(f"Date: {timezone.localdate()}", styles['Normal']),
        Spacer(1, 6 * mm),
    ]

    data = [[
        'Code', 'Name', 'Brand', 'Car Model',
        'Stock', 'Unit', 'Price (Yen)', 'Value (Yen)',
    ]]
    total_value = 0
    for p in Product.objects.select_related('category').order_by('code'):
        value = p.stock * p.price
        total_value += value
        data.append([
            p.code,
            Paragraph(escape(p.name), cell),
            Paragraph(escape(p.brand), cell),
            Paragraph(escape(p.car_model), cell),
            str(p.stock),
            p.unit,
            f'{p.price:,.0f}',
            f'{value:,.0f}',
        ])
    data.append(['', '', '', '', '', '', 'Total', f'{total_value:,.0f}'])

    table = Table(
        data,
        repeatRows=1,
        colWidths=[
            24 * mm, 62 * mm, 32 * mm, 32 * mm,
            18 * mm, 16 * mm, 34 * mm, 38 * mm,
        ],
    )
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#14273c')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#c9d1d9')),
        (
            'ROWBACKGROUNDS', (0, 1), (-1, -2),
            [colors.white, colors.HexColor('#f7f9fb')],
        ),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#dfeaf5')),
        ('ALIGN', (4, 0), (-1, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    elements.append(table)
    doc.build(elements)
    return response
