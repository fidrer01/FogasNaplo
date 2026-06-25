from datetime import datetime
from enum import Enum
from typing import List, Optional
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()


class Halfaj(str, Enum):
    PONTY = "Ponty"
    AMUR = "Amur"
    KESZEG = "Keszeg"
    CSUKA = "Csuka"
    BALIN = "Balin"


class Felhasznalo(Base):
    __tablename__ = "felhasznalok"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)

    napok = relationship("Nap", back_populates="tulajdonos", cascade="all, delete-orphan")


class Nap(Base):
    __tablename__ = "napok"

    id = Column(Integer, primary_key=True, index=True)
    felhasznalo_id = Column(Integer, ForeignKey("felhasznalok.id"), nullable=False)
    datum = Column(DateTime, default=datetime.utcnow, nullable=False)
    helyszin = Column(String(100), nullable=False)  # ÚJ: Itt tároljuk, hogy HOL horgásztál

    tulajdonos = relationship("Felhasznalo", back_populates="napok")
    szak = relationship("Hal", back_populates="nap", cascade="all, delete-orphan")


class Hal(Base):
    __tablename__ = "halak"

    id = Column(Integer, primary_key=True, index=True)
    nap_id = Column(Integer, ForeignKey("napok.id"), nullable=False)

    fajta = Column(SQLEnum(Halfaj), nullable=False)
    kg = Column(Float, nullable=False)
    hossz = Column(Float, nullable=False)
    kep = Column(String(255), nullable=True)
    kifogas_ideje = Column(DateTime, nullable=False)
    aktualis_idojaras = Column(String(255), nullable=True)
    nap = relationship("Nap", back_populates="szak")