"""
Script de populare a bazei de date cu date de test.
Rulează o singură dată: python seed.py
"""
from database import SessionLocal, engine
import models, auth

models.Base.metadata.create_all(bind=engine)

db = SessionLocal()

# ── Categorii ──────────────────────────────────
categorii = [
    models.Category(nume="Electronice", descriere="Gadgeturi și dispozitive electronice"),
    models.Category(nume="Îmbrăcăminte", descriere="Haine și accesorii"),
    models.Category(nume="Cărți", descriere="Cărți fizice și educative"),
    models.Category(nume="Sport", descriere="Echipamente și accesorii sportive"),
]
db.add_all(categorii)
db.flush()

# ── Produse ────────────────────────────────────
produse = [
    models.Product(
        nume="Laptop Pro 15",
        descriere="Laptop performant cu procesor i7, 16GB RAM, SSD 512GB",
        pret=3499.99, stoc=15,
        imagine_url="https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=400",
        categorie_id=categorii[0].id
    ),
    models.Product(
        nume="Căști Bluetooth XSound",
        descriere="Căști wireless cu noise cancelling activ, autonomie 30h",
        pret=349.99, stoc=40,
        imagine_url="https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400",
        categorie_id=categorii[0].id
    ),
    models.Product(
        nume="Smartphone Galaxy Z",
        descriere="Telefon flagship cu cameră 108MP și ecran AMOLED 120Hz",
        pret=2799.00, stoc=20,
        imagine_url="https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400",
        categorie_id=categorii[0].id
    ),
    models.Product(
        nume="Tricou Oversize Urban",
        descriere="100% bumbac organic, disponibil în 8 culori",
        pret=89.99, stoc=100,
        imagine_url="https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400",
        categorie_id=categorii[1].id
    ),
    models.Product(
        nume="Geacă Windbreaker",
        descriere="Jachetă impermeabilă și ușoară, perfectă pentru drumeții",
        pret=249.99, stoc=30,
        imagine_url="https://images.unsplash.com/photo-1591047139829-d91aecb6caea?w=400",
        categorie_id=categorii[1].id
    ),
    models.Product(
        nume="Clean Code - Robert Martin",
        descriere="Ghidul clasic pentru scrierea codului curat și mentenabil",
        pret=79.99, stoc=50,
        imagine_url="https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?w=400",
        categorie_id=categorii[2].id
    ),
    models.Product(
        nume="The Pragmatic Programmer",
        descriere="De la ucenic la maestru - carte esențială pentru orice dev",
        pret=89.99, stoc=35,
        imagine_url="https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=400",
        categorie_id=categorii[2].id
    ),
    models.Product(
        nume="Rucsac Hiking 40L",
        descriere="Rucsac ergonomic cu sistem ventilat, ideal pentru trekking",
        pret=329.99, stoc=25,
        imagine_url="https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=400",
        categorie_id=categorii[3].id
    ),
    models.Product(
        nume="Saltea Yoga Premium",
        descriere="6mm grosime, antiderapantă, eco-friendly",
        pret=149.99, stoc=60,
        imagine_url="https://images.unsplash.com/photo-1601925228148-b1e83b2b3e15?w=400",
        categorie_id=categorii[3].id
    ),
]
db.add_all(produse)
db.flush()

# ── Useri ──────────────────────────────────────
admin = models.User(
    nume="Administrator",
    email="admin@shop.ro",
    hashed_password=auth.hash_password("admin123"),
    is_admin=True
)
user = models.User(
    nume="Ion Popescu",
    email="ion@exemplu.ro",
    hashed_password=auth.hash_password("parola123"),
    is_admin=False
)
db.add_all([admin, user])
db.commit()

# ... (Aici ai codul unde creezi categoriile, produsele și le adaugi în sesiune) ...

# Salvarea datelor în baza de date
db.commit()

# Afișarea succesului în terminal (Toate cu paranteze!)
print("✅ Baza de date populată cu succes!")
print("─" * 40)
print(f"  Admin:  admin@shop.ro  / admin123")
print(f"  User:   ion@exemplu.ro / parola123")
print(f"  Categorii: {len(categorii)}")
print(f"  Produse: {len(produse)}")

# Închiderea conexiunii
db.close()
