from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# A kapcsolat stringje: mysql+pymysql://felhasználó:jelszó@szerver/adatbázisnév
# Hozz létre egy 'horgasznaplo' nevű üres adatbázist a MySQL-ben!
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:@localhost/horgasznaplo"

# Az 'engine' a motor, ami ténylegesen beszélget a MySQL-lel
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# A SessionLocal fogja kezelni az egyedi adatbázis lekérdezéseket (tranzakciókat)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Ebből a Base osztályból fognak örökölni a modelljeink (ez felel meg a JPA @Entity-nek)
Base = declarative_base()

# Ez egy kis segédfüggvény, ami minden API hívásnál ad egy adatbázis kapcsolatot, majd a végén le is zárja
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
