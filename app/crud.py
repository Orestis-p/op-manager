from decimal import Decimal

from sqlalchemy.orm import joinedload

from app import models


# --------------------
# Category functions
# --------------------
def get_categories(db):
    return db.query(models.Category).order_by(models.Category.id).all()


def get_category(db, category_id: int):
    return db.query(models.Category).filter(models.Category.id == category_id).first()


def get_category_by_name(db, name: str):
    return db.query(models.Category).filter(models.Category.name == name).first()


def create_category(db, name: str):
    category = models.Category(name=name)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


def update_category(db, category_id: int, name: str):
    category = get_category(db, category_id)
    if not category:
        return None

    category.name = name
    db.commit()
    db.refresh(category)
    return category


def delete_category(db, category_id: int):
    category = get_category(db, category_id)
    if not category:
        return False

    db.delete(category)
    db.commit()
    return True


# --------------------
# Product functions
# --------------------
def get_products(db):
    return db.query(models.Product).order_by(models.Product.id).all()


def get_product(db, product_id: int):
    return db.query(models.Product).filter(models.Product.id == product_id).first()


def get_product_by_sku(db, sku: str):
    return db.query(models.Product).filter(models.Product.sku == sku).first()


def create_product(db, name, sku, description, price, stock_quantity, category_id):
    product = models.Product(
        name=name,
        sku=sku,
        description=description,
        price=price,
        stock_quantity=stock_quantity,
        category_id=category_id
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def update_product(db, product_id, name, sku, description, price, stock_quantity, category_id):
    product = get_product(db, product_id)
    if not product:
        return None

    product.name = name
    product.sku = sku
    product.description = description
    product.price = price
    product.stock_quantity = stock_quantity
    product.category_id = category_id

    db.commit()
    db.refresh(product)
    return product


def delete_product(db, product_id: int):
    product = get_product(db, product_id)
    if not product:
        return False

    db.delete(product)
    db.commit()
    return True


def count_products(db):
    return db.query(models.Product).count()


def count_low_stock_products(db, threshold=10):
    return db.query(models.Product).filter(models.Product.stock_quantity < threshold).count()


# --------------------
# Order functions
# --------------------
def get_orders(db):
    return db.query(models.Order).order_by(models.Order.created_at.desc()).all()


def get_recent_orders(db, limit=5):
    return db.query(models.Order).order_by(models.Order.created_at.desc()).limit(limit).all()


def count_orders(db):
    return db.query(models.Order).count()


def get_order(db, order_id: int):
    return (
        db.query(models.Order)
        .options(joinedload(models.Order.items).joinedload(models.OrderItem.product))
        .filter(models.Order.id == order_id)
        .first()
    )


def create_order(db, items_data):
    if not items_data:
        return None, "Order must contain at least one product."

    total_amount = Decimal("0.00")
    order_items_to_create = []

    for item in items_data:
        product = get_product(db, item["product_id"])

        if not product:
            return None, f"Product with ID {item['product_id']} was not found."

        quantity = item["quantity"]

        if quantity <= 0:
            return None, f"Quantity for product '{product.name}' must be greater than 0."

        if product.stock_quantity < quantity:
            return None, f"Insufficient stock for '{product.name}'. Available: {product.stock_quantity}."

        line_total = product.price * quantity
        total_amount += line_total

        order_items_to_create.append({
            "product": product,
            "quantity": quantity,
            "unit_price": product.price
        })

    order = models.Order(total_amount=total_amount)
    db.add(order)
    db.flush()

    for item in order_items_to_create:
        order_item = models.OrderItem(
            order_id=order.id,
            product_id=item["product"].id,
            quantity=item["quantity"],
            unit_price=item["unit_price"]
        )
        db.add(order_item)

        item["product"].stock_quantity -= item["quantity"]

    db.commit()
    db.refresh(order)
    return order, None