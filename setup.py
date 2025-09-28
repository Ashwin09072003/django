#!/usr/bin/env python3
"""
Setup script for Django E-Commerce Store
This script helps set up the environment and database
"""

import os
import subprocess
import sys

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"Running: {description}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed: {e.stderr}")
        return False

def main():
    print("Setting up Django E-Commerce Store...")
    print("=" * 50)
    
    # Check if virtual environment exists
    if not os.path.exists('venv'):
        print("Creating virtual environment...")
        if not run_command('python -m venv venv', 'Virtual environment creation'):
            return False
    
    # Install requirements
    if not run_command('pip install -r requirements.txt', 'Installing requirements'):
        return False
    
    # Create .env file if it doesn't exist
    if not os.path.exists('.env'):
        print("Creating .env file...")
        env_content = """# Database Configuration
DB_NAME=ecommerce_db
DB_USER=postgres
DB_PASSWORD=password
DB_HOST=localhost
DB_PORT=5432

# Stripe Configuration (Replace with your actual test keys)
STRIPE_PUBLISHABLE_KEY=pk_test_your_publishable_key_here
STRIPE_SECRET_KEY=sk_test_your_secret_key_here
STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret_here
"""
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✓ .env file created")
        print("⚠️  Please update .env with your actual Stripe keys!")
    
    # Run migrations
    if not run_command('python manage.py makemigrations', 'Creating migrations'):
        return False
    
    if not run_command('python manage.py migrate', 'Running migrations'):
        return False
    
    # Populate sample data
    if not run_command('python manage.py populate_products', 'Populating sample products'):
        return False
    
    print("\n" + "=" * 50)
    print("Setup completed successfully!")
    print("\nNext steps:")
    print("1. Update .env file with your Stripe test keys")
    print("2. Create a superuser: python manage.py createsuperuser")
    print("3. Run the server: python manage.py runserver")
    print("4. Visit: http://127.0.0.1:8000/")
    print("\nFor detailed instructions, see README.md")

if __name__ == "__main__":
    main()
