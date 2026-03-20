from decimal import Decimal, InvalidOperation

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app import crud, models
from app.database import Base, engine, get_db

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    total_products = crud.count_products(db)
    total_orders = crud.count_orders(db)
    low_stock_products = crud.count_low_stock_products(db, threshold=10)
    recent_orders = crud.get_recent_orders(db, limit=5)

    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "total_products": total_products,
            "total_orders": total_orders,
            "low_stock_products": low_stock_products,
            "recent_orders": recent_orders,
        }
    )


# --------------------
# Category routes
# --------------------
@app.get("/categories", response_class=HTMLResponse)
def list_categories(request: Request, db: Session = Depends(get_db)):
    categories = crud.get_categories(db)
    return templates.TemplateResponse(
        "categories/list.html",
        {"request": request, "categories": categories}
    )


@app.get("/categories/new", response_class=HTMLResponse)
def new_category_form(request: Request):
    return templates.TemplateResponse(
        "categories/form.html",
        {
            "request": request,
            "category": None,
            "action": "/categories/new",
            "page_title": "Add Category"
        }
    )


@app.post("/categories/new", response_class=HTMLResponse)
def create_category(
    request: Request,
    name: str = Form(...),
    db: Session = Depends(get_db)
):
    name = name.strip()

    if not name:
        return templates.TemplateResponse(
            "categories/form.html",
            {
                "request": request,
                "category": None,
                "action": "/categories/new",
                "page_title": "Add Category",
                "error": "Category name is required."
            },
            status_code=400
        )

    existing_category = crud.get_category_by_name(db, name)
    if existing_category:
        return templates.TemplateResponse(
            "categories/form.html",
            {
                "request": request,
                "category": None,
                "action": "/categories/new",
                "page_title": "Add Category",
                "error": "A category with this name already exists."
            },
            status_code=400
        )

    crud.create_category(db, name)
    return RedirectResponse(url="/categories", status_code=303)


@app.get("/categories/{category_id}/edit", response_class=HTMLResponse)
def edit_category_form(category_id: int, request: Request, db: Session = Depends(get_db)):
    category = crud.get_category(db, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    return templates.TemplateResponse(
        "categories/form.html",
        {
            "request": request,
            "category": category,
            "action": f"/categories/{category_id}/edit",
            "page_title": "Edit Category"
        }
    )


@app.post("/categories/{category_id}/edit", response_class=HTMLResponse)
def update_category(
    category_id: int,
    request: Request,
    name: str = Form(...),
    db: Session = Depends(get_db)
):
    category = crud.get_category(db, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    name = name.strip()

    if not name:
        return templates.TemplateResponse(
            "categories/form.html",
            {
                "request": request,
                "category": category,
                "action": f"/categories/{category_id}/edit",
                "page_title": "Edit Category",
                "error": "Category name is required."
            },
            status_code=400
        )

    existing_category = crud.get_category_by_name(db, name)
    if existing_category and existing_category.id != category_id:
        return templates.TemplateResponse(
            "categories/form.html",
            {
                "request": request,
                "category": category,
                "action": f"/categories/{category_id}/edit",
                "page_title": "Edit Category",
                "error": "A category with this name already exists."
            },
            status_code=400
        )

    crud.update_category(db, category_id, name)
    return RedirectResponse(url="/categories", status_code=303)


@app.post("/categories/{category_id}/delete")
def delete_category(category_id: int, db: Session = Depends(get_db)):
    success = crud.delete_category(db, category_id)
    if not success:
        raise HTTPException(status_code=404, detail="Category not found")

    return RedirectResponse(url="/categories", status_code=303)


# --------------------
# Product routes
# --------------------
@app.get("/products", response_class=HTMLResponse)
def list_products(request: Request, db: Session = Depends(get_db)):
    products = crud.get_products(db)
    return templates.TemplateResponse(
        "products/list.html",
        {"request": request, "products": products}
    )


@app.get("/products/new", response_class=HTMLResponse)
def new_product_form(request: Request, db: Session = Depends(get_db)):
    categories = crud.get_categories(db)
    return templates.TemplateResponse(
        "products/form.html",
        {
            "request": request,
            "product": None,
            "categories": categories,
            "action": "/products/new",
            "page_title": "Add Product"
        }
    )


@app.post("/products/new", response_class=HTMLResponse)
def create_product(
    request: Request,
    name: str = Form(...),
    sku: str = Form(...),
    description: str = Form(""),
    price: Decimal = Form(...),
    stock_quantity: int = Form(...),
    category_id: int = Form(...),
    db: Session = Depends(get_db)
):
    categories = crud.get_categories(db)

    name = name.strip()
    sku = sku.strip().upper()
    description = description.strip()

    if not name:
        return templates.TemplateResponse(
            "products/form.html",
            {
                "request": request,
                "product": None,
                "categories": categories,
                "action": "/products/new",
                "page_title": "Add Product",
                "error": "Product name is required."
            },
            status_code=400
        )

    if not sku:
        return templates.TemplateResponse(
            "products/form.html",
            {
                "request": request,
                "product": None,
                "categories": categories,
                "action": "/products/new",
                "page_title": "Add Product",
                "error": "SKU is required."
            },
            status_code=400
        )

    if crud.get_product_by_sku(db, sku):
        return templates.TemplateResponse(
            "products/form.html",
            {
                "request": request,
                "product": None,
                "categories": categories,
                "action": "/products/new",
                "page_title": "Add Product",
                "error": "A product with this SKU already exists."
            },
            status_code=400
        )

    if price <= 0:
        return templates.TemplateResponse(
            "products/form.html",
            {
                "request": request,
                "product": None,
                "categories": categories,
                "action": "/products/new",
                "page_title": "Add Product",
                "error": "Price must be greater than 0."
            },
            status_code=400
        )

    if stock_quantity < 0:
        return templates.TemplateResponse(
            "products/form.html",
            {
                "request": request,
                "product": None,
                "categories": categories,
                "action": "/products/new",
                "page_title": "Add Product",
                "error": "Stock quantity cannot be negative."
            },
            status_code=400
        )

    if not crud.get_category(db, category_id):
        return templates.TemplateResponse(
            "products/form.html",
            {
                "request": request,
                "product": None,
                "categories": categories,
                "action": "/products/new",
                "page_title": "Add Product",
                "error": "Please select a valid category."
            },
            status_code=400
        )

    crud.create_product(db, name, sku, description, price, stock_quantity, category_id)
    return RedirectResponse(url="/products", status_code=303)


@app.get("/products/{product_id}/edit", response_class=HTMLResponse)
def edit_product_form(product_id: int, request: Request, db: Session = Depends(get_db)):
    product = crud.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    categories = crud.get_categories(db)

    return templates.TemplateResponse(
        "products/form.html",
        {
            "request": request,
            "product": product,
            "categories": categories,
            "action": f"/products/{product_id}/edit",
            "page_title": "Edit Product"
        }
    )


@app.post("/products/{product_id}/edit", response_class=HTMLResponse)
def update_product(
    product_id: int,
    request: Request,
    name: str = Form(...),
    sku: str = Form(...),
    description: str = Form(""),
    price: Decimal = Form(...),
    stock_quantity: int = Form(...),
    category_id: int = Form(...),
    db: Session = Depends(get_db)
):
    product = crud.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    categories = crud.get_categories(db)

    name = name.strip()
    sku = sku.strip().upper()
    description = description.strip()

    if not name:
        return templates.TemplateResponse(
            "products/form.html",
            {
                "request": request,
                "product": product,
                "categories": categories,
                "action": f"/products/{product_id}/edit",
                "page_title": "Edit Product",
                "error": "Product name is required."
            },
            status_code=400
        )

    if not sku:
        return templates.TemplateResponse(
            "products/form.html",
            {
                "request": request,
                "product": product,
                "categories": categories,
                "action": f"/products/{product_id}/edit",
                "page_title": "Edit Product",
                "error": "SKU is required."
            },
            status_code=400
        )

    existing_product = crud.get_product_by_sku(db, sku)
    if existing_product and existing_product.id != product_id:
        return templates.TemplateResponse(
            "products/form.html",
            {
                "request": request,
                "product": product,
                "categories": categories,
                "action": f"/products/{product_id}/edit",
                "page_title": "Edit Product",
                "error": "A product with this SKU already exists."
            },
            status_code=400
        )

    if price <= 0:
        return templates.TemplateResponse(
            "products/form.html",
            {
                "request": request,
                "product": product,
                "categories": categories,
                "action": f"/products/{product_id}/edit",
                "page_title": "Edit Product",
                "error": "Price must be greater than 0."
            },
            status_code=400
        )

    if stock_quantity < 0:
        return templates.TemplateResponse(
            "products/form.html",
            {
                "request": request,
                "product": product,
                "categories": categories,
                "action": f"/products/{product_id}/edit",
                "page_title": "Edit Product",
                "error": "Stock quantity cannot be negative."
            },
            status_code=400
        )

    if not crud.get_category(db, category_id):
        return templates.TemplateResponse(
            "products/form.html",
            {
                "request": request,
                "product": product,
                "categories": categories,
                "action": f"/products/{product_id}/edit",
                "page_title": "Edit Product",
                "error": "Please select a valid category."
            },
            status_code=400
        )

    crud.update_product(db, product_id, name, sku, description, price, stock_quantity, category_id)
    return RedirectResponse(url="/products", status_code=303)


@app.post("/products/{product_id}/delete")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    success = crud.delete_product(db, product_id)
    if not success:
        raise HTTPException(status_code=404, detail="Product not found")

    return RedirectResponse(url="/products", status_code=303)


# --------------------
# Order routes
# --------------------
@app.get("/orders", response_class=HTMLResponse)
def list_orders(request: Request, db: Session = Depends(get_db)):
    orders = crud.get_orders(db)
    return templates.TemplateResponse(
        "orders/list.html",
        {"request": request, "orders": orders}
    )


@app.get("/orders/new", response_class=HTMLResponse)
def new_order_form(request: Request, db: Session = Depends(get_db)):
    products = crud.get_products(db)
    return templates.TemplateResponse(
        "orders/form.html",
        {
            "request": request,
            "products": products,
            "error": None
        }
    )


@app.post("/orders/new", response_class=HTMLResponse)
async def create_order(request: Request, db: Session = Depends(get_db)):
    form = await request.form()

    product_ids = form.getlist("product_id")
    quantities = form.getlist("quantity")

    items_data = []

    for product_id, quantity in zip(product_ids, quantities):
        if not product_id or not quantity:
            continue

        try:
            product_id_int = int(product_id)
            quantity_int = int(quantity)
        except ValueError:
            products = crud.get_products(db)
            return templates.TemplateResponse(
                "orders/form.html",
                {
                    "request": request,
                    "products": products,
                    "error": "Invalid product or quantity value."
                },
                status_code=400
            )

        if quantity_int > 0:
            items_data.append({
                "product_id": product_id_int,
                "quantity": quantity_int
            })

    order, error = crud.create_order(db, items_data)

    if error:
        products = crud.get_products(db)
        return templates.TemplateResponse(
            "orders/form.html",
            {
                "request": request,
                "products": products,
                "error": error
            },
            status_code=400
        )

    return RedirectResponse(url=f"/orders/{order.id}", status_code=303)


@app.get("/orders/{order_id}", response_class=HTMLResponse)
def order_detail(order_id: int, request: Request, db: Session = Depends(get_db)):
    order = crud.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return templates.TemplateResponse(
        "orders/detail.html",
        {"request": request, "order": order}
    )
