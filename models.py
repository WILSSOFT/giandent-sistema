from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
import datetime
from database import Base

class Paciente(Base):
    __tablename__ = "pacientes"

    id = Column(Integer, primary_key=True, index=True)
    dni = Column(String, unique=True, index=True) # <--- NUEVA COLUMNA    
    nombre_completo = Column(String, index=True)
    telefono = Column(String)
    email = Column(String, unique=True, index=True)

    # Relación bidireccional: Un paciente tiene múltiples citas
    citas = relationship("Cita", back_populates="paciente")

class Cita(Base):
    __tablename__ = "citas"

    id = Column(Integer, primary_key=True, index=True)
    fecha_hora = Column(DateTime, default=datetime.datetime.utcnow)
    motivo_consulta = Column(String)
    estado = Column(String, default="Pendiente") # Pendiente, Confirmada, Cancelada
    
    # Llave foránea que conecta con la tabla de pacientes
    paciente_id = Column(Integer, ForeignKey("pacientes.id"))

    # Relación inversa: Esta cita pertenece a un paciente específico
    paciente = relationship("Paciente", back_populates="citas")