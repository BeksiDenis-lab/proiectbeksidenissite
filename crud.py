from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
import models, schemas, auth


# ──────────────────────────────────────────────
# USERS
# ──────────────────────────────────────────────

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed = auth.hash_password(user.password)
    db_user = models.User(
        nume=user.nume,
        email=user.email,
        hashed_password=hashed
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


# ──────────────────────────────────────────────
# CATEGORIES
# ──────────────────────────────────────────────

def get_categories(db: Session):
    return db.query(models.Category).all()

def create_category(db: Session, cat: schemas.CategoryCreate):
    db_cat = models.Category(**cat.model_dump())
    db.add(db_cat)
    db.commit()
    db.refresh(db_cat)
    return db_cat

def delete_category(db: Session, cat_id: int):
    db.query(models.Category).filter(models.Category.id == cat_id).delete()
    db.commit()


# ──────────────────────────────────────────────
# PRODUCTS
# ──────────────────────────────────────────────

def get_products(
    db: Session,
    categorie_id: Optional[int] = None,
    search: Optional[str] = None,
    min_pret: Optional[float] = None,
    max_pret: Optional[float] = None
):
    query = db.query(models.Product)
    if categorie_id:
        query = query.filter(models.Product.categorie_id == categorie_id)
    if search:
        query = query.filter(
            or_(
                models.Product.nume.ilike(f"%{search}%"),
                models.Product.descriere.ilike(f"%{search}%")
            )
        )
    if min_pret is not None:
        query = query.filter(models.Product.pret >= min_pret)
    if max_pret is not None:
        query = query.filter(models.Product.pret <= max_pret)
    return query.all()

def get_product(db: Session, produs_id: int):
    return db.query(models.Product).filter(models.Product.id == produs_id).first()

def create_product(db: Session, produs: schemas.ProductCreate):
    db_produs = models.Product(**produs.model_dump())
    db.add(db_produs)
    db.commit()
    db.refresh(db_produs)
    return db_produs

def update_product(db: Session, produs_id: int, produs: schemas.ProductCreate):
    db_produs = get_product(db, produs_id)
    if not db_produs:
        return None
    for key, val in produs.model_dump().items():
        setattr(db_produs, key, val)
    db.commit()
    db.refresh(db_produs)
    return db_produs

def delete_product(db: Session, produs_id: int):
    db.query(models.Product).filter(models.Product.id == produs_id).delete()
    db.commit()


# ──────────────────────────────────────────────
# CART
# ──────────────────────────────────────────────

def get_cart(db: Session, user_id: int):
    return db.query(models.CartItem).filter(models.CartItem.user_id == user_id).all()

def add_to_cart(db: Session, user_id: int, item: schemas.CartItemCreate):
    # Dacă produsul există deja în coș, mărește cantitatea
    existing = db.query(models.CartItem).filter(
        models.CartItem.user_id == user_id,
        models.CartItem.produs_id == item.produs_id
    ).first()
    if existing:
        existing.cantitate += item.cantitate
        db.commit()
        db.refresh(existing)
        return existing
    db_item = models.CartItem(user_id=user_id, **item.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

def update_cart_item(db: Session, item_id: int, user_id: int, cantitate: int):
    item = db.query(models.CartItem).filter(
        models.CartItem.id == item_id,
        models.CartItem.user_id == user_id
    ).first()
    if not item:
        return None
    if cantitate <= 0:
        db.delete(item)
        db.commit()
        return None
    item.cantitate = cantitate
    db.commit()
    db.refresh(item)
    return item

def remove_from_cart(db: Session, item_id: int, user_id: int):
    db.query(models.CartItem).filter(
        models.CartItem.id == item_id,
        models.CartItem.user_id == user_id
    ).delete()
    db.commit()

def clear_cart(db: Session, user_id: int):
    db.query(models.CartItem).filter(models.CartItem.user_id == user_id).delete()
    db.commit()


# ──────────────────────────────────────────────
# ORDERS
# ──────────────────────────────────────────────

def create_order(db: Session, user_id: int, comanda: schemas.OrderCreate, cos: list):
    total = sum(item.produs.pret * item.cantitate for item in cos)
    db_order = models.Order(
        user_id=user_id,
        adresa_livrare=comanda.adresa_livrare,
        total=total
    )
    db.add(db_order)
    db.flush()  # obținem id-ul comenzii

    for item in cos:
        db_item = models.OrderItem(
            comanda_id=db_order.id,
            produs_id=item.produs_id,
            cantitate=item.cantitate,
            pret_unitar=item.produs.pret
        )
        db.add(db_item)
        # Scade stocul
        item.produs.stoc -= item.cantitate

    clear_cart(db, user_id)
    db.commit()
    db.refresh(db_order)
    return db_order

def get_user_orders(db: Session, user_id: int):
    return db.query(models.Order).filter(models.Order.user_id == user_id).all()

def get_order(db: Session, comanda_id: int, user_id: int):
    return db.query(models.Order).filter(
        models.Order.id == comanda_id,
        models.Order.user_id == user_id
    ).first()

def get_all_orders(db: Session):
    return db.query(models.Order).all()

def update_order_status(db: Session, comanda_id: int, status: str):
    comanda = db.query(models.Order).filter(models.Order.id == comanda_id).first()
    if not comanda:
        return None
    comanda.status = status
    db.commit()
    db.refresh(comanda)
    return comanda
