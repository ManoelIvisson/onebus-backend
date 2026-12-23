from models.motorista_veiculo import motorista_veiculo
from config import db
from typing import TYPE_CHECKING, Optional
from models.usuario import Usuario
from sqlalchemy.orm import mapped_column, Mapped, relationship
from sqlalchemy import Integer, ForeignKey, String

if TYPE_CHECKING:
  from models.veiculo import Veiculo
class Motorista(Usuario):
  __tablename__ = 'motorista'

  cnh: Mapped[str] = mapped_column(String, unique=True)
  status: Mapped[str] = mapped_column(String, default="ativo")
  
  veiculos: Mapped[list['Veiculo']] = relationship(
    secondary=motorista_veiculo, back_populates="motoristas"
  )

  def to_dict(self):
        return {
            "id": self.id,
            "cpf": self.cpf,
            "nome_completo": self.nome_completo,
            "cnh": self.cnh,
            "status": self.status,
            "role": "motorista"
        }
  
