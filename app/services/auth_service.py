from flask_jwt_extended import create_access_token
from models.administrador import Administrador
from models.motorista import Motorista

def autenticar_usuario(cpf: str, senha: str):
    # Remove possíveis pontos/traços do CPF
    cpf_limpo = "".join(filter(str.isdigit, cpf))

    # 1. Tenta encontrar como Administrador
    admin = Administrador.query.filter_by(cpf=cpf_limpo).first()
    if admin and admin.check_senha(senha):
        token = create_access_token(
            identity=str(admin.id),
            additional_claims={"role": "admin", "nome": admin.nome_completo}
        )
        return {"access_token": token, "usuario": admin.to_dict()}, None

    # 2. Tenta encontrar como Motorista (caso queira login de motorista depois)
    motorista = Motorista.query.filter_by(cpf=cpf_limpo).first()
    if motorista and motorista.check_senha(senha):
        token = create_access_token(
            identity=str(motorista.id),
            additional_claims={"role": "motorista", "nome": motorista.nome_completo}
        )
        return {
            "access_token": token,
            "usuario": {
                "id": motorista.id,
                "cpf": motorista.cpf,
                "nome_completo": motorista.nome_completo,
                "role": "motorista"
            }
        }, None

    return None, "CPF ou senha inválidos."
