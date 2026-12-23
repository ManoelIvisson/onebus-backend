from config import db
from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import String
from werkzeug.security import generate_password_hash, check_password_hash

class Usuario(db.Model):
  __abstract__ = True

  id: Mapped[int] = mapped_column(autoincrement=True, primary_key=True)
  cpf: Mapped[str] = mapped_column(String(14), unique=True)
  nome_completo: Mapped[str] = mapped_column(String(100))
  senha: Mapped[str] = mapped_column(String(255))

  def set_senha(self, senha_plana: str):
    self.senha = generate_password_hash(senha_plana)

  def check_senha(self, senha_plana: str) -> bool:
    return check_password_hash(self.senha, senha_plana)
