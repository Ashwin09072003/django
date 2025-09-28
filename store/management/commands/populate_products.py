from django.core.management.base import BaseCommand
from store.models import Product


class Command(BaseCommand):
    help = 'Populate the database with sample products'

    def handle(self, *args, **options):
        products_data = [
            {
                'name': 'Wireless Bluetooth Headphones',
                'description': 'High-quality wireless headphones with noise cancellation and 30-hour battery life. Perfect for music lovers and professionals.',
                'price': 99.99,
                'image_url': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&h=300&fit=crop'
            },
            {
                'name': 'Smart Fitness Watch',
                'description': 'Advanced fitness tracker with heart rate monitoring, GPS, and water resistance. Track your workouts and stay healthy.',
                'price': 199.99,
                'image_url': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400&h=300&fit=crop'
            },
            {
                'name': 'Portable Phone Charger',
                'description': 'High-capacity portable charger with fast charging technology. Keep your devices powered throughout the day.',
                'price': 29.99,
                'image_url': 'https://images.unsplash.com/photo-1609592808266-1a0b0b0b0b0b?w=400&h=300&fit=crop'
            }
        ]

        for product_data in products_data:
            product, created = Product.objects.get_or_create(
                name=product_data['name'],
                defaults=product_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Created product: {product.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Product already exists: {product.name}')
                )

        self.stdout.write(
            self.style.SUCCESS('Successfully populated products!')
        )
