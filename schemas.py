from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# Esquema para recibir y validar los datos de un nuevo paciente
class PacienteCreate(BaseModel):
    dni: str              # <--- NUEVO CAMPO AGREGADO
    nombre_completo: str
    telefono: str
    email: str

# Esquema para devolver los datos al frontend (incluyendo el ID que generó la base de datos)
class PacienteResponse(PacienteCreate):
    id: int

    class Config:
        from_attributes = True

# Esquema para recibir los datos al agendar una nueva cita
class CitaCreate(BaseModel):
    motivo_consulta: str
    paciente_id: int  # Es crucial saber a qué paciente le pertenece la cita

# Esquema para devolver los datos de la cita (incluyendo fecha automática y estado)
class CitaResponse(BaseModel):
    id: int
    fecha_hora: datetime
    motivo_consulta: str
    estado: str
    paciente_id: int

    class Config:
        from_attributes = True

# Esquema para actualizar el estado de una cita
class CitaUpdate(BaseModel):
    estado: str