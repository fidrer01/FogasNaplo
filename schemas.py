from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from models import Halfaj

# ==========================================
# 1. FELHASZNÁLÓ SCHEMÁK
# ==========================================
class FelhasznaloBase(BaseModel):
    name: str

# Ezt várjuk a React-től (POST kérés)
class FelhasznaloCreate(FelhasznaloBase):
    pass

# Ezt küldjük vissza a React-nek (Válasz)
class FelhasznaloResponse(FelhasznaloBase):
    id: int

    class Config:
        from_attributes = True # Ez mondja meg, hogy SQLAlchemy modellből is tudjon olvasni

# ==========================================
# 2. NAP SCHEMÁK (Horgászat napja és helyszíne)
# ==========================================
class NapBase(BaseModel):
    datum: datetime
    helyszin: str

class NapCreate(NapBase):
    felhasznalo_id: int # Tudnunk kell, ki horgászott

class NapResponse(NapBase):
    id: int
    felhasznalo_id: int

    class Config:
        from_attributes = True

# ==========================================
# 3. HAL SCHEMÁK (A konkrét fogás)
# ==========================================
class HalBase(BaseModel):
    fajta: Halfaj
    kg: float
    hossz: float
    kep: Optional[str] = None # Az Optional azt jelenti, hogy nem kötelező megadni
    kifogas_ideje: datetime
    aktualis_idojaras: Optional[str] = None

class HalCreate(HalBase):
    nap_id: int # Tudnunk kell, melyik napon fogták

class HalResponse(HalBase):
    id: int
    nap_id: int

    class Config:
        from_attributes = True