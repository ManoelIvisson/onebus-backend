from config import db
from models.usuario import Usuario

class Administrador(Usuario):
    __tablename__ = "administrador"

    # Relacionamento 1:N com Trajeto (conforme seu DER)
    trajetos = db.relationship("Trajeto", back_populates="administrador", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "cpf": self.cpf,
            "nome_completo": self.nome_completo,
            "role": "admin"
        }
