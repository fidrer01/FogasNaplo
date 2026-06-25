from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from models import Halfaj

# ==========================================
# 1. FELHASZNÁLÓ SCHEMÁK
# ==========================================
class FelhasznaloBase(BaseModel):
    name: str

class FelhasznaloCreate(FelhasznaloBase):
    pass

class FelhasznaloResponse(FelhasznaloBase):
    id: int

    class Config:
        from_attributes = True

# ==========================================
# 2. NAP SCHEMÁK
# ==========================================
class NapBase(BaseModel):
    datum: datetime
    helyszin: str

class NapCreate(NapBase):
    felhasznalo_id: int

class NapResponse(NapBase):
    id: int
    felhasznalo_id: int

    class Config:
        from_attributes = True

# ==========================================
# 3. HAL SCHEMÁK
# ==========================================
class HalBase(BaseModel):
    fajta: Halfaj
    kg: float
    hossz: float
    kep: Optional[str] = None
    # KIVETTÜK A KIFOGÁS IDEJÉT INNEN, MERT MÁR NEM KÉRJÜK BE A FELHASZNÁLÓTÓL!

class HalCreate(HalBase):
    nap_id: int

class HalResponse(HalBase):
    id: int
    nap_id: int
    aktualis_idojaras: Optional[str] = None
    kifogas_ideje: datetime # HOZZÁADTUK IDE, HOGY A VÁLASZBAN LÁSSUK MIKOR LETT RÖGZÍTVE

    class Config:
        from_attributes = True