from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List
from database import engine, Base, SessionLocal
import models, schemas

# Construimos las tablas en SQLite
Base.metadata.create_all(bind=engine)

app = FastAPI(title="API Giean Dent")

# ==========================================
# PERMISOS CORS (El puente de seguridad)
# ==========================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],
)

# Dependencia para manejar la base de datos
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Ruta de prueba
@app.get("/")
def read_root():
    return {"mensaje": "El servidor de Giean Dent está en línea."}

import urllib.request
import json

# ==========================================
# RUTA PUENTE: CONSULTA DE DNI EXTERNA
# ==========================================
@app.get("/api-dni/{dni}")
def consultar_dni_externo(dni: str):
    try:
        url = f"https://api.apis.net.pe/v1/dni?numero={dni}"
        # Python hace la consulta "disfrazado" de navegador para evitar bloqueos
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            return data
    except Exception as e:
        raise HTTPException(status_code=400, detail="Error consultando el DNI en el servidor externo.")

from pydantic import BaseModel

class Credenciales(BaseModel):
    usuario: str
    password: str

# ==========================================
# RUTA DE SEGURIDAD (LOGIN)
# ==========================================
@app.post("/login/")
def iniciar_sesion(credenciales: Credenciales):
    # Definimos nuestro usuario y contraseña maestra
    if credenciales.usuario == "admin" and credenciales.password == "gieandent2026":
        return {"token": "llave-maestra-giean-12345"}
    else:
        raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")    

# ==========================================
# RUTAS DE PACIENTES
# ==========================================
@app.post("/pacientes/", response_model=schemas.PacienteResponse)
def crear_paciente(paciente: schemas.PacienteCreate, db: Session = Depends(get_db)):
    nuevo_paciente = models.Paciente(
        dni=paciente.dni, # <--- LO AGREGAMOS AQUÍ
        nombre_completo=paciente.nombre_completo,
        telefono=paciente.telefono,
        email=paciente.email
    )
    
    try:
        db.add(nuevo_paciente)
        db.commit()
        db.refresh(nuevo_paciente)
        return nuevo_paciente
    except IntegrityError:
        # Si choca la regla UNIQUE de SQL, deshacemos la operación y enviamos un error 400
        db.rollback()
        raise HTTPException(status_code=400, detail="El correo electrónico ya está registrado en el sistema.")

# Ruta para consultar pacientes (La habías omitido accidentalmente)
@app.get("/pacientes/", response_model=List[schemas.PacienteResponse])
def leer_pacientes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Paciente).offset(skip).limit(limit).all()
    
# ==========================================
# RUTAS DE CITAS
# ==========================================
@app.post("/citas/", response_model=schemas.CitaResponse)
def agendar_cita(cita: schemas.CitaCreate, db: Session = Depends(get_db)):
    nueva_cita = models.Cita(
        motivo_consulta=cita.motivo_consulta,
        paciente_id=cita.paciente_id
    )
    db.add(nueva_cita)
    db.commit()
    db.refresh(nueva_cita)
    return nueva_cita

@app.get("/citas/", response_model=List[schemas.CitaResponse])
def leer_citas(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Cita).offset(skip).limit(limit).all()

# ==========================================
# RUTAS DE ACTUALIZACIÓN Y ELIMINACIÓN
# ==========================================
@app.put("/citas/{cita_id}", response_model=schemas.CitaResponse)
def actualizar_estado_cita(cita_id: int, cita_actualizada: schemas.CitaUpdate, db: Session = Depends(get_db)):
    # Buscamos la cita por su ID
    cita = db.query(models.Cita).filter(models.Cita.id == cita_id).first()
    if not cita:
        raise HTTPException(status_code=404, detail="Cita no encontrada")
    
    # Actualizamos el estado y guardamos
    cita.estado = cita_actualizada.estado
    db.commit()
    db.refresh(cita)
    return cita

@app.delete("/citas/{cita_id}")
def eliminar_cita(cita_id: int, db: Session = Depends(get_db)):
    # Buscamos la cita
    cita = db.query(models.Cita).filter(models.Cita.id == cita_id).first()
    if not cita:
        raise HTTPException(status_code=404, detail="Cita no encontrada")
    
    # La borramos de la base de datos
    db.delete(cita)
    db.commit()
    return {"mensaje": "Cita eliminada correctamente"}