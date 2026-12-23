from config import db
from typing import TYPE_CHECKING
import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey
from models.trajeto_veiculo import trajeto_veiculo
from typing import Optional

if TYPE_CHECKING:
  from models.ponto_trajeto import PontoTrajeto
  from models.trajeto import Trajeto

class Trajeto(db.Model):
  __tablename__ = 'trajeto'

  id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
  nome: Mapped[str] = mapped_column(String(50))
  horario_inicio: Mapped[datetime.time] = mapped_column()
  horario_final: Mapped[datetime.time] = mapped_column()
  dias_semana: Mapped[str] = mapped_column(String(20), default="0,1,2,3,4")

  viagens: Mapped[list['Viagem']] = relationship(
    back_populates='trajeto'
  )

  pontos: Mapped[list['PontoTrajeto']] = relationship(back_populates='trajeto')

  veiculos: Mapped[list['Veiculo']] = relationship(
    secondary=trajeto_veiculo,
    back_populates='trajetos'
  )

  administrador_id: Mapped[Optional[int]] = mapped_column(
    ForeignKey("administrador.id"), nullable=True
  )

  administrador: Mapped[Optional["Administrador"]] = relationship(
    "Administrador", back_populates="trajetos"
  )
