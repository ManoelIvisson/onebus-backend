from datetime import datetime
from config import db
from flask import Blueprint, request, jsonify, render_template
from models.trajeto import Trajeto
from models.veiculo import Veiculo
from models.ponto_trajeto import PontoTrajeto

trajeto_bp = Blueprint('view_trajeto', __name__)

@trajeto_bp.route('/create', methods=['POST'])
def create_trajeto():
    data = request.get_json()

    try:
        inicio = datetime.strptime(
            data['horario_inicio'], '%H:%M'
        ).time()

        final = datetime.strptime(
            data['horario_final'], '%H:%M'
        ).time()

        pontos = [
            PontoTrajeto(
                latitude=p['latitude'],
                longitude=p['longitude'],
                e_origem=p.get('e_origem', False),
                e_destino=p.get('e_destino', False)
            )
            for p in data['pontos']
        ]

        trajeto = Trajeto(
            nome=data['nome'],
            horario_inicio=inicio,
            horario_final=final,
            pontos=pontos
        )

        veiculos_ids = data.get('veiculos_ids', [])
        if veiculos_ids:
            trajeto.veiculos = Veiculo.query.filter(Veiculo.id.in_(veiculos_ids)).all()

        db.session.add(trajeto)
        db.session.commit()

        return jsonify({
            'status': 'created',
            'id': trajeto.id
        }), 201

    except Exception as e:
        db.session.rollback()

        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@trajeto_bp.route('/get-all', methods=['GET'])
def get_trajetos():
    try:
        trajetos = Trajeto.query.all()

        resposta = []

        for trajeto in trajetos:
            resposta.append({
                "id": trajeto.id,
                "nome": trajeto.nome,
                "horario_inicio": trajeto.horario_inicio.strftime("%H:%M"),
                "horario_final": trajeto.horario_final.strftime("%H:%M"),
                "pontos": [
                    {
                        "id": ponto.id,
                        "latitude": ponto.latitude,
                        "longitude": ponto.longitude,
                        "e_origem": ponto.e_origem,
                        "e_destino": ponto.e_destino
                    }
                    for ponto in trajeto.pontos
                ],
                "dias_semana": trajeto.dias_semana,
                "veiculos": [
                    {
                        "id": v.id,
                        "placa": v.placa,
                        "modelo": v.modelo
                    }
                    for v in trajeto.veiculos
                ],
            })

        return jsonify({
            "status": "success",
            "data": resposta
        }), 200

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@trajeto_bp.route('/delete/<int:trajeto_id>', methods=['DELETE'])
def delete_trajeto(trajeto_id):
    try:
        trajeto = Trajeto.query.get(trajeto_id)

        if not trajeto:
            return jsonify({
                "status": "error",
                "message": "Trajeto não encontrado."
            }), 404

        PontoTrajeto.query.filter_by(
            trajeto_id=trajeto_id
        ).delete()

        db.session.delete(trajeto)

        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Trajeto excluído com sucesso."
        }), 200

    except Exception as e:
        db.session.rollback()

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@trajeto_bp.route('/update/<int:trajeto_id>', methods=['PUT'])
def update_trajeto(trajeto_id):
    data = request.get_json()

    try:
        trajeto = Trajeto.query.get(trajeto_id)

        if not trajeto:
            return jsonify({
                "status": "error",
                "message": "Trajeto não encontrado."
            }), 404

        inicio = datetime.strptime(
            data['horario_inicio'], '%H:%M'
        ).time()

        final = datetime.strptime(
            data['horario_final'], '%H:%M'
        ).time()

        # Atualiza os dados principais do trajeto
        trajeto.nome = data['nome']
        trajeto.horario_inicio = inicio
        trajeto.horario_final = final

        for ponto in list(trajeto.pontos):
            db.session.delete(ponto)

        trajeto.pontos = []

        novos_pontos = [
            PontoTrajeto(
                latitude=p['latitude'],
                longitude=p['longitude'],
                e_origem=p.get('e_origem', False),
                e_destino=p.get('e_destino', False)
            )
            for p in data['pontos']
        ]

        trajeto.pontos.extend(novos_pontos)

        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Trajeto atualizado com sucesso.",
            "id": trajeto.id
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

