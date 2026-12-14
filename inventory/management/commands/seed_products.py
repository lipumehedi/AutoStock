# AutoStock — 8 ta sample product ek command e add korar jonno
# Chalano:  python manage.py seed_products
# Abar chalale duplicate hobe na — code diye check kore, thakle skip kore.
# Category na thakle nijei baniye ney (Tire / Engine / Oil / Filter).
# Stock ekhane sorasori boshano hoy, tai chart e IN hishebe dekhabe na —
# chart sudhu IN/OUT movement theke hoy.

from django.core.management.base import BaseCommand

from inventory.models import Category, Product

# (code, name, category, brand, car_model, price, min_stock, stock)
PRODUCTS = [
    ('TIR-001', 'Tire 195/65R15', 'Tire', 'Bridgestone', 'Prius', 12000, 4, 15),
    ('TIR-002', 'Tire 185/60R15', 'Tire', 'Yokohama', 'Aqua', 9800, 4, 15),
    ('ENG-001', 'Spark Plug', 'Engine', 'NGK', 'Corolla', 1500, 10, 20),
    ('ENG-002', 'Timing Belt', 'Engine', 'Mitsuboshi', 'Fit', 6500, 3, 10),
    ('OIL-001', 'Engine Oil 0W-20 (4L)', 'Oil', 'Castrol', 'Prius', 5800, 5, 15),
    ('OIL-002', 'Engine Oil 5W-30 (4L)', 'Oil', 'Mobil', 'Note', 5200, 5, 15),
    ('FLT-001', 'Oil Filter', 'Filter', 'Denso', 'Aqua', 1200, 10, 20),
    ('FLT-002', 'Air Filter', 'Filter', 'Bosch', 'Corolla', 2400, 6, 15),
]


class Command(BaseCommand):
    help = 'Add 8 sample products (Tire / Engine / Oil / Filter) — safe to run again.'

    def handle(self, *args, **options):
        added = 0
        skipped = 0
        for code, name, category_name, brand, car_model, price, min_stock, stock in PRODUCTS:
            category, _ = Category.objects.get_or_create(name=category_name)
            _, created = Product.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'category': category,
                    'brand': brand,
                    'car_model': car_model,
                    'unit': 'pcs',
                    'stock': stock,
                    'min_stock': min_stock,
                    'price': price,
                },
            )
            if created:
                added += 1
                self.stdout.write(self.style.SUCCESS(f'Added {code} - {name}'))
            else:
                skipped += 1
                self.stdout.write(f'Skipped {code} - already exists')
        self.stdout.write(
            self.style.SUCCESS(f'Done: {added} added, {skipped} skipped.')
        )
