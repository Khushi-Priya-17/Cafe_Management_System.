# Cafe Management System (`cafe_manage`)

A full-stack web application built with **Django** to streamline daily cafe operations—from table reservations and menu management to order processing, inventory tracking, staff management, and sales reporting.

## Features
- **Menu Management (`menu`):** Create, update, and organize food and beverage items and categories.
- **Order Processing (`orders`):** Take, track, and manage customer orders efficiently.
- **Table Management (`tables`):** Monitor table availability, seating, and active table orders.
- **Inventory Tracking (`inventory`):** Keep track of stock levels and cafe supplies.
- **Staff Management (`staff`):** Manage employee records, roles, and schedules.
- **Reports & Analytics (`reports`):** Generate insights into sales, orders, and overall cafe performance.
- **Core Dashboard (`core`):** Central navigation and overview of daily operations.

## Project Structure
```text
cafe_manage/
├── cafe_project/   # Main Django project settings and URLs
├── core/           # Core views and main dashboard
├── inventory/      # Stock and supply management
├── menu/           # Menu items and pricing
├── orders/         # Customer order workflow
├── reports/        # Sales and performance reports
├── staff/          # Staff management module
├── tables/         # Table status and management
├── templates/      # HTML templates
├── static/         # CSS, JavaScript, and static assets
├── manage.py       # Django CLI utility
├── seed_data.py    # Script to populate sample data
└── test_system.py  # Automated system tests
```

## Tech Stack
- **Backend:** Python, Django
- **Frontend:** HTML, CSS, JavaScript (Django Templates)
- **Database:** SQLite (default Django database)

## How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com.
   cd Cafe_Management_System.
   ```

2. **Install dependencies:**
   ```bash
   pip install django
   ```

3. **Apply database migrations:**
   ```bash
   python manage.py migrate
   ```

4. **(Optional) Load sample data:**
   ```bash
   python seed_data.py
   ```

5. **Start the development server:**
   ```bash
   python manage.py runserver
   ```

6. **Open in your browser:**
   Visit `http://127.0.0` to use the application.

## Running Tests
To verify that all modules are working properly, run:
```bash
python test_system.py
```
