from datetime import datetime
from enum import Enum
from typing import List, Optional
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()


# 1. Halfajok Enum definíciója
class Halfaj(str, Enum):
    PONTY = "Ponty"
    AMUR = "Amur"
    KESZEG = "Keszeg"
    CSUKA = "Csuka"
    BALIN = "Balin"


# 2. Felhasználó Modell
class Felhasznalo(Base):
    __tablename__ = "felhasznalok"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)

    # Kapcsolat a horgásznapokkal (Egy felhasználónak több napja lehet)
    napok = relationship("Nap", back_populates="tulajdonos", cascade="all, delete-orphan")


# 3. Horgásznap Modell (Mikor és Hol)
class Nap(Base):
    __tablename__ = "napok"

    id = Column(Integer, primary_key=True, index=True)
    felhasznalo_id = Column(Integer, ForeignKey("felhasznalok.id"), nullable=False)
    datum = Column(DateTime, default=datetime.utcnow, nullable=False)
    helyszin = Column(String(100), nullable=False)  # ÚJ: Itt tároljuk, hogy HOL horgásztál

    # Kapcsolatok
    tulajdonos = relationship("Felhasznalo", back_populates="napok")
    szak = relationship("Hal", back_populates="nap", cascade="all, delete-orphan")


# 4. Hal Modell (Milyen hal, súly, hossz, időjárás)
class Hal(Base):
    __tablename__ = "halak"

    id = Column(Integer, primary_key=True, index=True)
    nap_id = Column(Integer, ForeignKey("napok.id"), nullable=False)

    fajta = Column(SQLEnum(Halfaj), nullable=False)
    kg = Column(Float, nullable=False)  # Súly (törtszám is lehet)
    hossz = Column(Float, nullable=False)  # ÚJ: A leghosszabb hal statisztikához (cm)
    kep = Column(String(255), nullable=True)  # Kép URL vagy fájlnév
    kifogas_ideje = Column(DateTime, nullable=False)
    aktualis_idojaras = Column(String(255), nullable=True)  # Ide mentjük az API-ból jövő adatot json/string formában

    # Kapcsolat a nappal
    nap = relationship("Nap", back_populates="szak")