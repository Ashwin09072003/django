"""
Django settings for ecommerce_project project with SQLite fallback.
Use this if you don't have PostgreSQL set up.
"""

from .settings import *

# Override database to use SQLite
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

print("Using SQLite database for easier setup.")
print("For production, use PostgreSQL with the main settings.py")
