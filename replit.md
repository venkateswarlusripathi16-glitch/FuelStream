# Overview

The Fuel Delivery Portal is a web application that enables customers to order petrol or diesel online for doorstep delivery. The system provides a complete fuel ordering workflow including user authentication, fuel ordering with quantity selection, secure payment processing, and order management. It features both customer-facing interfaces and an admin dashboard for managing orders, inventory, and fuel pricing.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Template Engine**: Jinja2 templating with Flask for server-side rendering
- **UI Framework**: Bootstrap 5 with dark theme for responsive design
- **JavaScript**: Vanilla JavaScript for client-side interactions, form validation, and UI enhancements
- **Icons**: Font Awesome for consistent iconography throughout the application

## Backend Architecture
- **Web Framework**: Flask with modular structure separating routes, models, and forms
- **Authentication**: Flask-Login for session management with role-based access (admin vs regular users)
- **Database ORM**: SQLAlchemy with Flask-SQLAlchemy for database operations
- **Form Handling**: Flask-WTF with WTForms for form validation and CSRF protection
- **Password Security**: Werkzeug for password hashing and verification

## Database Design
- **Users Table**: Stores customer and admin information with authentication credentials
- **Orders Table**: Tracks fuel orders with status progression (pending → confirmed → delivering → delivered)
- **FuelPrice Table**: Maintains current pricing for petrol and diesel with historical tracking
- **Inventory Table**: Manages fuel stock levels for availability checking

## Security Architecture
- **Session Management**: Flask sessions with configurable secret key
- **Password Protection**: Werkzeug password hashing for secure credential storage
- **CSRF Protection**: Flask-WTF provides CSRF tokens for form submissions
- **Input Validation**: Server-side validation using WTForms validators
- **Role-Based Access**: Admin and customer role separation with protected routes

## Application Structure
- **MVC Pattern**: Clear separation of models (database), views (templates), and controllers (routes)
- **Form Classes**: Dedicated form classes for login, registration, ordering, and payment
- **Database Initialization**: Automatic table creation and admin user setup on startup
- **Error Handling**: Custom error pages and flash messaging system

# External Dependencies

## Core Framework Dependencies
- **Flask**: Web application framework
- **Flask-SQLAlchemy**: Database ORM and connection management
- **Flask-Login**: User session and authentication management
- **Flask-WTF**: Form handling and CSRF protection
- **WTForms**: Form validation and rendering

## Frontend Dependencies
- **Bootstrap 5**: CSS framework with dark theme support
- **Font Awesome**: Icon library for UI elements
- **Custom CSS**: Application-specific styling and theme customization

## Database
- **SQLite**: Default database (development)
- **PostgreSQL**: Production database support via DATABASE_URL environment variable
- **SQLAlchemy**: Database connection pooling and query optimization

## Security Dependencies
- **Werkzeug**: Password hashing utilities and security helpers
- **ProxyFix**: WSGI middleware for handling proxy headers in production

## Development Dependencies
- **Python Logging**: Built-in logging configuration for debugging
- **Environment Variables**: Configuration management for secrets and database URLs