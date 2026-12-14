from django.db.models import F

from .models import Product


def low_stock(request):
    """Bell notification data for every page (used by base.html)."""
    if not request.user.is_authenticated:
        return {}
    qs = Product.objects.filter(stock__lte=F('min_stock')).order_by('stock')
    return {
        'low_stock_count': qs.count(),
        'low_stock_products': qs[:5],
    }
