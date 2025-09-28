# Django E-Commerce Store with Stripe Integration

A simple Django e-commerce application that allows users to browse products, add them to cart, and complete payments using Stripe Checkout in test mode.

## Features

- **Product Display**: Shows 3 fixed products with descriptions and prices
- **Shopping Cart**: Add/remove items with quantity controls
- **Stripe Integration**: Secure payment processing using Stripe Checkout
- **Order Management**: View recent paid orders on the same page
- **Responsive Design**: Bootstrap-based UI that works on all devices
- **Double-Submit Protection**: Prevents duplicate payments and broken states

## Assumptions Made

Since the specification was sparse, I made the following design decisions:

1. **Single Page Application**: All functionality (products, cart, orders) on one page for better UX
2. **Stripe Checkout**: Chosen over Payment Intents for simplicity and better user experience
3. **PostgreSQL Database**: More robust than SQLite for production use
4. **No User Authentication**: Simplified for demo purposes (optional per requirements)
5. **Fixed Products**: 3 sample products as specified
6. **Order Display**: Shows recent paid orders in a "My Orders" section

## Architecture & Flow

### Payment Flow (Stripe Checkout)
1. User selects products and quantities
2. Clicks "Buy Now" button
3. Frontend sends cart data to Django backend
4. Backend creates Order and OrderItems in database
5. Backend creates Stripe Checkout session
6. User redirected to Stripe Checkout page
7. After payment, user redirected back to success page
8. Order status updated to "paid"
9. User sees success message and updated orders list

### Why Stripe Checkout vs Payment Intents
- **Checkout**: Better UX with hosted payment page, handles all payment methods
- **Payment Intents**: More complex, requires custom payment forms
- **Decision**: Checkout chosen for simplicity and reliability

## Double-Charge Prevention

1. **Frontend Protection**:
   - Button disabled during processing
   - Loading state prevents multiple clicks
   - JavaScript flag prevents concurrent requests

2. **Backend Protection**:
   - Unique Stripe session IDs prevent duplicate sessions
   - Order status tracking prevents reprocessing
   - CSRF protection on all forms

3. **Database Constraints**:
   - Unique constraint on stripe_session_id
   - Order status validation

## Setup Instructions

### Prerequisites
- Python 3.8+
- PostgreSQL 12+
- Stripe account (for test keys)

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd django-ecommerce
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   Copy `env_example.txt` to `.env` and update with your actual Stripe keys:
   ```bash
   cp env_example.txt .env
   ```
   Then edit `.env` with your actual Stripe keys from https://dashboard.stripe.com

5. **Set up PostgreSQL database**:
   ```sql
   CREATE DATABASE ecommerce_db;
   CREATE USER postgres WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE ecommerce_db TO postgres;
   ```

6. **Run migrations**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

7. **Create superuser**:
   ```bash
   python manage.py createsuperuser
   ```

8. **Populate sample data**:
   ```bash
   python manage.py populate_products
   ```

9. **Run the development server**:
   ```bash
   python manage.py runserver
   ```

10. **Access the application**:
    - Main store: http://127.0.0.1:8000/
    - Admin panel: http://127.0.0.1:8000/admin/

## Stripe Configuration

1. **Get Test Keys**:
   - Sign up at https://stripe.com
   - Go to Developers > API Keys
   - Copy Publishable key and Secret key (test mode)

2. **Set up Webhook** (Optional but recommended):
   - Go to Developers > Webhooks
   - Add endpoint: `http://your-domain.com/webhook/`
   - Select event: `checkout.session.completed`
   - Copy webhook signing secret

## Testing Payments

Use Stripe's test card numbers:
- **Success**: 4242 4242 4242 4242
- **Decline**: 4000 0000 0000 0002
- **Requires Authentication**: 4000 0025 0000 3155

Use any future expiry date and any 3-digit CVC.

## Code Quality & Logic

### Design Patterns Used
- **MVC Architecture**: Clear separation of models, views, and templates
- **Django Best Practices**: Proper use of forms, models, and views
- **Error Handling**: Comprehensive try-catch blocks
- **Security**: CSRF protection, input validation, SQL injection prevention

### Key Features
- **Responsive Design**: Mobile-first Bootstrap implementation
- **User Experience**: Loading states, success/error messages
- **Data Integrity**: Proper model relationships and constraints
- **Performance**: Efficient database queries and caching considerations

### Security Measures
- CSRF protection on all forms
- Input validation and sanitization
- Secure Stripe integration
- Environment variable configuration
- SQL injection prevention through ORM

## File Structure

```
django-ecommerce/
├── ecommerce_project/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── store/
│   ├── __init__.py
│   ├── admin.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── management/
│   │   └── commands/
│   │       └── populate_products.py
│   └── templates/
│       └── store/
│           └── home.html
├── requirements.txt
├── README.md
└── AI-assist.md
```

## Troubleshooting

### Common Issues

1. **Database Connection Error**:
   - Ensure PostgreSQL is running
   - Check database credentials in `.env`
   - Verify database exists

2. **Stripe Errors**:
   - Verify API keys are correct
   - Ensure keys are in test mode
   - Check webhook configuration

3. **Static Files Not Loading**:
   - Run `python manage.py collectstatic` (if using production settings)

### Support

For issues or questions, please check the Django and Stripe documentation:
- [Django Documentation](https://docs.djangoproject.com/)
- [Stripe Documentation](https://stripe.com/docs)

## License

This project is for educational purposes. Please ensure you comply with Stripe's terms of service when using their API.
