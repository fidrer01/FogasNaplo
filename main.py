from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime  # ÚJ IMPORT AZ AUTOMATIKUS IDŐHÖZ
import models
import schemas
from database import engine, get_db
import requests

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
    db_felhasznalo = models.Felhasznalo(name=felhasznalo.name)
    db.add(db_felhasznalo)
    db.commit()
    db.refresh(db_felhasznalo)
    return db_felhasznalo


@app.get("/felhasznalok/keres/{nev}")
def get_felhasznalo_id_by_nev(nev: str, db: Session = Depends(get_db)):
    felhasznalo = db.query(models.Felhasznalo).filter(models.Felhasznalo.name == nev).first()
    if not felhasznalo:
        raise HTTPException(status_code=404, detail="Felhasználó nem található ezzel a névvel")
    return {"id": felhasznalo.id, "neve": felhasznalo.name}


@app.get("/felhasznalok/{felhasznalo_id}")
def get_felhasznalo_adatai(felhasznalo_id: int, db: Session = Depends(get_db)):
    felhasznalo = db.query(models.Felhasznalo).filter(models.Felhasznalo.id == felhasznalo_id).first()
    if not felhasznalo:
        raise HTTPException(status_code=404, detail="Felhasználó nem található")

    eredmeny = {
        "id": felhasznalo.id,
        "neve": felhasznalo.name,
        "horgasznapok": []
    }

    for nap in felhasznalo.napok:
        nap_adat = {
            "nap_id": nap.id,
            "datum": nap.datum,
            "helyszin": nap.helyszin,
            "fogott_halak": nap.szak
        }
        eredmeny["horgasznapok"].append(nap_adat)

    return eredmeny


# ==========================================
# 2. NAP VÉGPONTOK
# ==========================================
@app.post("/napok/", response_model=schemas.NapResponse)
def create_nap(nap: schemas.NapCreate, db: Session = Depends(get_db)):
    letezo_felhasznalo = db.query(models.Felhasznalo).filter(models.Felhasznalo.id == nap.felhasznalo_id).first()
    if not letezo_felhasznalo:
        raise HTTPException(status_code=404, detail="Felhasználó nem található")

    db_nap = models.Nap(**nap.dict())
    db.add(db_nap)
    db.commit()
    db.refresh(db_nap)
    return db_nap


# ==========================================
# 3. HAL VÉGPONTOK
# ==========================================
@app.post("/halak/", response_model=schemas.HalResponse)
def create_hal(hal: schemas.HalCreate, db: Session = Depends(get_db)):
    letezo_nap = db.query(models.Nap).filter(models.Nap.id == hal.nap_id).first()
    if not letezo_nap:
        raise HTTPException(status_code=404, detail="Horgásznap nem található")

    idojaras_adat = "Ismeretlen (API hiba)"
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={letezo_nap.helyszin}&count=1&language=hu"
        geo_response = requests.get(geo_url).json()

        if "results" in geo_response and len(geo_response["results"]) > 0:
            lat = geo_response["results"][0]["latitude"]
            lon = geo_response["results"][0]["longitude"]

            weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,wind_speed_10m,precipitation&timezone=auto"
            weather_response = requests.get(weather_url).json()

            if "current" in weather_response:
                current = weather_response["current"]
                temp = current.get("temperature_2m", "")
                wind = current.get("wind_speed_10m", "")
                precip = current.get("precipitation", "")

                idojaras_adat = f"{temp}°C, Szél: {wind} km/h, Csapadék: {precip} mm"
        else:
            idojaras_adat = f"Helyszín ({letezo_nap.helyszin}) nem található a térképen"

    except Exception as e:
        print(f"Hiba történt az időjárás lekérésekor: {e}")

    # Átalakítjuk a beérkező adatokat szótárrá, felülírjuk az időjárást és AUTOMATIKUSAN megadjuk az időt!
    hal_adatok_mentesre = hal.dict()
    hal_adatok_mentesre["aktualis_idojaras"] = idojaras_adat
    hal_adatok_mentesre["kifogas_ideje"] = datetime.now()  # <--- EZ RÖGZÍTI AZ AKTUÁLIS PERCET

    db_hal = models.Hal(**hal_adatok_mentesre)
    db.add(db_hal)
    db.commit()
    db.refresh(db_hal)
    return db_hal


@app.get("/halak/", response_model=list[schemas.HalResponse])
def get_halak(db: Session = Depends(get_db)):
    return db.query(models.Hal).all()


@app.put("/halak/{hal_id}", response_model=schemas.HalResponse)
def update_hal(hal_id: int, hal: schemas.HalCreate, db: Session = Depends(get_db)):
    letezo_hal = db.query(models.Hal).filter(models.Hal.id == hal_id).first()
    if not letezo_hal:
        raise HTTPException(status_code=404, detail="Hal nem található")

    for key, value in hal.dict().items():
        if key not in ["nap_id", "kifogas_ideje"]:
            setattr(letezo_hal, key, value)

    db.commit()
    db.refresh(letezo_hal)
    return letezo_hal


@app.delete("/halak/{hal_id}")
def delete_hal(hal_id: int, db: Session = Depends(get_db)):
    letezo_hal = db.query(models.Hal).filter(models.Hal.id == hal_id).first()
    if not letezo_hal:
        raise HTTPException(status_code=404, detail="Hal nem található")

    db.delete(letezo_hal)
    db.commit()
    return {"uzenet": "A hal sikeresen törölve", "torolt_id": hal_id}