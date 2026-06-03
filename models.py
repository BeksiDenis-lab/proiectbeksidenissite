from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    nume = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_admin = Column(Boolean, default=False)
    creat_la = Column(DateTime(timezone=True), server_default=func.now())

    cos = relationship("CartItem", back_populates="user", cascade="all, delete-orphan")
    comenzi = relationship("Order", back_populates="user")


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    nume = Column(String(100), nullable=False)
    descriere = Column(Text, nullable=True)

    produse = relationship("Product", back_populates="categorie")


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    nume = Column(String(200), nullable=False)
    descriere = Column(Text, nullable=True)
    pret = Column(Float, nullable=False)
    stoc = Column(Integer, default=0)
    imagine_url = Column(String(500), nullable=True)
    categorie_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    creat_la = Column(DateTime(timezone=True), server_default=func.now())

    categorie = relationship("Category", back_populates="produse")
    cart_items = relationship("CartItem", back_populates="produs")
    order_items = relationship("OrderItem", back_populates="produs")


class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    produs_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    cantitate = Column(Integer, default=1)
    adaugat_la = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="cos")
    produs = relationship("Product", back_populates="cart_items")


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String(50), default="in_asteptare")
    adresa_livrare = Column(Text, nullable=False)
    total = Column(Float, nullable=False)
    creat_la = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="comenzi")
    items = relationship("OrderItem", back_populates="comanda", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    comanda_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    produs_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    cantitate = Column(Integer, nullable=False)
    pret_unitar = Column(Float, nullable=False)   # prețul la momentul comenzii

    comanda = relationship("Order", back_populates="items")
    produs = relationship("Product", back_populates="order_items")
