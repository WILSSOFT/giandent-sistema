from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

# Generamos un archivo local llamado gieandent.db para guardar los datos
SQLALCHEMY_DATABASE_URL = "sqlite:///./gieandent.db"

# Configuramos el motor de conexión
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para que nuestros modelos hereden de ella
Base = declarative_base()