OP Manager is a full-stack inventory and order management web application built for a liquor store. It allows users to manage product categories, maintain a product catalog, create customer orders, and track stock levels in real time.

For this app i used the tech stack above:
- Backend: FastAPI
- Frontend: Jinja2 Templates + Bootstrap 5
- Database: PostgreSQL
- ORM: SQLAlchemy
- Server: Uvicorn
- Language: Python

I chose FastAPI because it is lightweight, clean and easy to structure for a CRUD application.

I used PostgreSQL because it is a relational database that fits this project well, especially for handling relationships between categories, products, orders, and order items.

For the frontend, I used Jinja2 templates with Bootstrap to avoid a separate frontend framework and keep the app simple but still build a usable interface.

## Main Entities

- **Category**: stores product categories
- **Product**: stores product details such as name, SKU, price, stock quantity, and category
- **Order**: stores order header information such as date and total amount
- **OrderItem**: stores the products and quantities included in each order

## Project Structure

- `main.py` – FastAPI routes
- `models.py` – database models
- `crud.py` – database operations
- `database.py` – database connection setup
- `templates/` – HTML templates

## Setup and Run Instructions

### 1. Clone the repository

~~~powershell
git clone <https://github.com/Orestis-p/op-manager.git>
cd op-manager
~~~

### 2. Create and activate a virtual environment

~~~powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
~~~

### 3. Install dependencies

~~~powershell
pip install -r requirements.txt
~~~

### 4. Create the database

Create a PostgreSQL database named `inventory_db`.

### 5. Configure the `.env` file

Create a `.env` file in the project root and add:

~~~env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/inventory_db
~~~

Replace `your_password` with your PostgreSQL password.

### 6. Run the application

~~~powershell
python -m uvicorn app.main:app --reload
~~~

### 7. Open the application

Open this URL in your browser:

http://127.0.0.1:8000






