from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# ──────────────────────────────────────────────
# USER
# ──────────────────────────────────────────────

class UserCreate(BaseModel):
    nume: str
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    nume: str
    email: str
    is_admin: bool
    creat_la: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str


# ──────────────────────────────────────────────
# CATEGORY
# ──────────────────────────────────────────────

class CategoryCreate(BaseModel):
    nume: str
    descriere: Optional[str] = None

class CategoryOut(BaseModel):
    id: int
    nume: str
    descriere: Optional[str]

    class Config:
        from_attributes = True


# ──────────────────────────────────────────────
# PRODUCT
# ──────────────────────────────────────────────

class ProductCreate(BaseModel):
    nume: str
    descriere: Optional[str] = None
    pret: float
    stoc: int = 0
    imagine_url: Optional[str] = None
    categorie_id: Optional[int] = None

class ProductOut(BaseModel):
    id: int
    nume: str
    descriere: Optional[str]
    pret: float
    stoc: int
    imagine_url: Optional[str]
    categorie_id: Optional[int]
    categorie: Optional[CategoryOut]
    creat_la: datetime

    class Config:
        from_attributes = True


# ──────────────────────────────────────────────
# CART
# ──────────────────────────────────────────────

class CartItemCreate(BaseModel):
    produs_id: int
    cantitate: int = 1

class CartItemOut(BaseModel):
    id: int
    produs_id: int
    cantitate: int
    produs: ProductOut

    class Config:
        from_attributes = True


# ──────────────────────────────────────────────
# ORDER
# ──────────────────────────────────────────────

class OrderItemOut(BaseModel):
    id: int
    produs_id: int
    cantitate: int
    pret_unitar: float
    produs: ProductOut

    class Config:
        from_attributes = True

class OrderCreate(BaseModel):
    adresa_livrare: str

class OrderOut(BaseModel):
    id: int
    user_id: int
    status: str
    adresa_livrare: str
    total: float
    creat_la: datetime
    items: List[OrderItemOut] = []

    class Config:
        from_attributes = True
