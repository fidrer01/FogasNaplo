from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import models
import schemas
from database import engine, get_db

# Adatbázis táblák létrehozása (ha még nincsenek)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Horgásznapló API")


@app.get("/")
def read_root():
    return {"uzenet": "A Horgásznapló API fut!"}


# ==========================================
# 1. FELHASZNÁLÓ VÉGPONTOK
# ==========================================
@app.post("/felhasznalok/", response_model=schemas.FelhasznaloResponse)
def create_felhasznalo(felhasznalo: schemas.FelhasznaloCreate, db: Session = Depends(get_db)):
    # Új adatbázis modell létrehozása
    db_felhasznalo = models.Felhasznalo(name=felhasznalo.name)
    db.add(db_felhasznalo)  # Hozzáadás a munkamenethez
    db.commit()  # Mentés az adatbázisba (SQL INSERT)
    db.refresh(db_felhasznalo)  # Az új generált ID lekérése a MySQL-ből
    return db_felhasznalo


@app.get("/felhasznalok/keres/{nev}")
def get_felhasznalo_id_by_nev(nev: str, db: Session = Depends(get_db)):
    # 1. Lekérdezzük a felhasználót a pontos név alapján
    felhasznalo = db.query(models.Felhasznalo).filter(models.Felhasznalo.name == nev).first()

    if not felhasznalo:
        raise HTTPException(status_code=404, detail="Felhasználó nem található ezzel a névvel")

    # 2. Visszaadjuk az ID-t és a nevet
    return {"id": felhasznalo.id, "neve": felhasznalo.name}


@app.get("/felhasznalok/{felhasznalo_id}")
def get_felhasznalo_adatai(felhasznalo_id: int, db: Session = Depends(get_db)):
    # 1. Lekérdezzük a felhasználót az ID alapján
    felhasznalo = db.query(models.Felhasznalo).filter(models.Felhasznalo.id == felhasznalo_id).first()

    if not felhasznalo:
        raise HTTPException(status_code=404, detail="Felhasználó nem található")

    # 2. Összeállítjuk a választ
    # Mivel a models.py-ban megadtuk a relationship-eket, a 'felhasznalo.napok'
    # automatikusan betölti az összes horgásznapot, a 'nap.szak' pedig a halakat!
    eredmeny = {
        "id": felhasznalo.id,
        "neve": felhasznalo.name,
        "horgasznapok": []
    }

    # Végigmegyünk a felhasználó horgásznapjain
    for nap in felhasznalo.napok:
        nap_adat = {
            "nap_id": nap.id,
            "datum": nap.datum,
            "helyszin": nap.helyszin,
            "fogott_halak": nap.szak  # Itt vannak a halak, amiket aznap fogott!
        }
        eredmeny["horgasznapok"].append(nap_adat)

    return eredmeny


# ==========================================
# 2. NAP VÉGPONTOK
# ==========================================
@app.post("/napok/", response_model=schemas.NapResponse)
def create_nap(nap: schemas.NapCreate, db: Session = Depends(get_db)):
    # Ellenőrizzük, hogy létezik-e a felhasználó
    letezo_felhasznalo = db.query(models.Felhasznalo).filter(models.Felhasznalo.id == nap.felhasznalo_id).first()
    if not letezo_felhasznalo:
        raise HTTPException(status_code=404, detail="Felhasználó nem található")

    db_nap = models.Nap(**nap.dict())  # A **nap.dict() kibontja az adatokat (dátum, helyszín, felhasznalo_id)
    db.add(db_nap)
    db.commit()
    db.refresh(db_nap)
    return db_nap


# ==========================================
# 3. HAL VÉGPONTOK
# ==========================================
@app.post("/halak/", response_model=schemas.HalResponse)
def create_hal(hal: schemas.HalCreate, db: Session = Depends(get_db)):
    # Ellenőrizzük, hogy létezik-e a nap
    letezo_nap = db.query(models.Nap).filter(models.Nap.id == hal.nap_id).first()
    if not letezo_nap:
        raise HTTPException(status_code=404, detail="Horgásznap nem található")

    # (Ide fogjuk később beszúrni a külső időjárás API hívást!)

    db_hal = models.Hal(**hal.dict())
    db.add(db_hal)
    db.commit()
    db.refresh(db_hal)
    return db_hal


# Lekérdezzük az összes eddig fogott halat
@app.get("/halak/", response_model=list[schemas.HalResponse])
def get_halak(db: Session = Depends(get_db)):
    return db.query(models.Hal).all()