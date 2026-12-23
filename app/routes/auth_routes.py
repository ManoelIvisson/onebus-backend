from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from services.auth_service import autenticar_usuario
from models.administrador import Administrador
from config import db

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    cpf = data.get("cpf")
    senha = data.get("senha")

    if not cpf or not senha:
        return jsonify({"erro": "CPF e senha são obrigatórios."}), 400

    resultado, erro = autenticar_usuario(cpf, senha)
    if erro:
        return jsonify({"erro": erro}), 401

    return jsonify(resultado), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    claims = get_jwt()
    return jsonify({
        "id": get_jwt_identity(),
        "nome_completo": claims.get("nome"),
        "role": claims.get("role")
    }), 200


# Rota opcional para cadastrar o primeiro admin (em produção, proteja com role_required("admin"))
@auth_bp.route("/register-admin", methods=["POST"])
def register_admin():
    data = request.get_json() or {}
    cpf = "".join(filter(str.isdigit, data.get("cpf", "")))
    nome = data.get("nome_completo")
    senha = data.get("senha")

    if not cpf or not nome or not senha:
        return jsonify({"erro": "Campos obrigatórios: cpf, nome_completo, senha."}), 400

    if Administrador.query.filter_by(cpf=cpf).first():
        return jsonify({"erro": "Já existe um administrador com este CPF."}), 409

    admin = Administrador(cpf=cpf, nome_completo=nome)
    admin.set_senha(senha)

    db.session.add(admin)
    db.session.commit()

    return jsonify(admin.to_dict()), 201
