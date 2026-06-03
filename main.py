from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List, Optional
import models, schemas, crud, auth
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ShopAPI",
    description="REST API pentru un magazin online - proiect semestrial",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer(auto_error=False)

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    if not credentials:
        raise HTTPException(status_code=401, detail="Token lipsă")
    user = auth.verify_token(credentials.credentials, db)
    if not user:
        raise HTTPException(status_code=401, detail="Token invalid")
    return user

def get_current_admin(current_user = Depends(get_current_user)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Acces interzis - doar admin")
    return current_user

# ──────────────────────────────────────────────
# AUTH
# ──────────────────────────────────────────────

@app.post("/auth/register", response_model=schemas.UserOut, tags=["Auth"])
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """Înregistrare utilizator nou"""
    if crud.get_user_by_email(db, user.email):
        raise HTTPException(status_code=400, detail="Email deja înregistrat")
    return crud.create_user(db, user)

@app.post("/auth/login", response_model=schemas.Token, tags=["Auth"])
def login(credentials: schemas.LoginRequest, db: Session = Depends(get_db)):
    """Autentificare și obținere token JWT"""
    user = auth.authenticate_user(db, credentials.email, credentials.password)
    if not user:
        raise HTTPException(status_code=401, detail="Email sau parolă greșită")
    token = auth.create_token({"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}

@app.get("/auth/me", response_model=schemas.UserOut, tags=["Auth"])
def me(current_user = Depends(get_current_user)):
    """Date utilizator curent"""
    return current_user

# ──────────────────────────────────────────────
# CATEGORII
# ──────────────────────────────────────────────

@app.get("/categorii", response_model=List[schemas.CategoryOut], tags=["Categorii"])
def list_categorii(db: Session = Depends(get_db)):
    """Lista tuturor categoriilor"""
    return crud.get_categories(db)

@app.post("/categorii", response_model=schemas.CategoryOut, tags=["Categorii"])
def create_categorie(cat: schemas.CategoryCreate, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    """Creare categorie nouă (admin)"""
    return crud.create_category(db, cat)

@app.delete("/categorii/{cat_id}", tags=["Categorii"])
def delete_categorie(cat_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    """Ștergere categorie (admin)"""
    crud.delete_category(db, cat_id)
    return {"mesaj": "Categorie ștearsă"}

# ──────────────────────────────────────────────
# PRODUSE
# ──────────────────────────────────────────────

@app.get("/produse", response_model=List[schemas.ProductOut], tags=["Produse"])
def list_produse(
    categorie_id: Optional[int] = None,
    search: Optional[str] = None,
    min_pret: Optional[float] = None,
    max_pret: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """Lista produselor cu filtrare opțională"""
    return crud.get_products(db, categorie_id, search, min_pret, max_pret)

@app.get("/produse/{produs_id}", response_model=schemas.ProductOut, tags=["Produse"])
def get_produs(produs_id: int, db: Session = Depends(get_db)):
    """Detalii produs după ID"""
    produs = crud.get_product(db, produs_id)
    if not produs:
        raise HTTPException(status_code=404, detail="Produs negăsit")
    return produs

@app.post("/produse", response_model=schemas.ProductOut, tags=["Produse"])
def create_produs(produs: schemas.ProductCreate, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    """Adăugare produs nou (admin)"""
    return crud.create_product(db, produs)

@app.put("/produse/{produs_id}", response_model=schemas.ProductOut, tags=["Produse"])
def update_produs(produs_id: int, produs: schemas.ProductCreate, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    """Actualizare produs (admin)"""
    updated = crud.update_product(db, produs_id, produs)
    if not updated:
        raise HTTPException(status_code=404, detail="Produs negăsit")
    return updated

@app.delete("/produse/{produs_id}", tags=["Produse"])
def delete_produs(produs_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    """Ștergere produs (admin)"""
    crud.delete_product(db, produs_id)
    return {"mesaj": "Produs șters"}

# ──────────────────────────────────────────────
# COȘ DE CUMPĂRĂTURI
# ──────────────────────────────────────────────

@app.get("/cos", response_model=List[schemas.CartItemOut], tags=["Coș"])
def get_cos(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Vizualizare coș utilizator curent"""
    return crud.get_cart(db, current_user.id)

@app.post("/cos", response_model=schemas.CartItemOut, tags=["Coș"])
def add_in_cos(item: schemas.CartItemCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Adăugare produs în coș"""
    produs = crud.get_product(db, item.produs_id)
    if not produs:
        raise HTTPException(status_code=404, detail="Produs negăsit")
    if produs.stoc < item.cantitate:
        raise HTTPException(status_code=400, detail="Stoc insuficient")
    return crud.add_to_cart(db, current_user.id, item)

@app.put("/cos/{item_id}", response_model=schemas.CartItemOut, tags=["Coș"])
def update_cos(item_id: int, cantitate: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Actualizare cantitate în coș"""
    updated = crud.update_cart_item(db, item_id, current_user.id, cantitate)
    if not updated:
        raise HTTPException(status_code=404, detail="Item negăsit în coș")
    return updated

@app.delete("/cos/{item_id}", tags=["Coș"])
def remove_din_cos(item_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Eliminare produs din coș"""
    crud.remove_from_cart(db, item_id, current_user.id)
    return {"mesaj": "Produs eliminat din coș"}

@app.delete("/cos", tags=["Coș"])
def golire_cos(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Golire coș complet"""
    crud.clear_cart(db, current_user.id)
    return {"mesaj": "Coș golit"}

# ──────────────────────────────────────────────
# COMENZI
# ──────────────────────────────────────────────

@app.post("/comenzi", response_model=schemas.OrderOut, tags=["Comenzi"])
def plaseaza_comanda(comanda: schemas.OrderCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Plasare comandă din coșul curent"""
    cos = crud.get_cart(db, current_user.id)
    if not cos:
        raise HTTPException(status_code=400, detail="Coșul este gol")
    return crud.create_order(db, current_user.id, comanda, cos)

@app.get("/comenzi", response_model=List[schemas.OrderOut], tags=["Comenzi"])
def list_comenzi(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Lista comenzilor utilizatorului curent"""
    return crud.get_user_orders(db, current_user.id)

@app.get("/comenzi/{comanda_id}", response_model=schemas.OrderOut, tags=["Comenzi"])
def get_comanda(comanda_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Detalii comandă"""
    comanda = crud.get_order(db, comanda_id, current_user.id)
    if not comanda:
        raise HTTPException(status_code=404, detail="Comandă negăsită")
    return comanda

@app.put("/comenzi/{comanda_id}/status", tags=["Comenzi"])
def update_status_comanda(comanda_id: int, status: str, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    """Actualizare status comandă (admin)"""
    allowed = ["in_asteptare", "procesare", "expediata", "livrata", "anulata"]
    if status not in allowed:
        raise HTTPException(status_code=400, detail=f"Status invalid. Permis: {allowed}")
    comanda = crud.update_order_status(db, comanda_id, status)
    if not comanda:
        raise HTTPException(status_code=404, detail="Comandă negăsită")
    return {"mesaj": f"Status actualizat: {status}"}

@app.get("/admin/comenzi", response_model=List[schemas.OrderOut], tags=["Admin"])
def all_comenzi(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    """Toate comenzile (admin)"""
    return crud.get_all_orders(db)
