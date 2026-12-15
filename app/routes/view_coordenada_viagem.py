from sqlalchemy import null
from config import db
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify, render_template
from models.coordenada_viagem import CoordenadaViagem
from models.veiculo import Veiculo
from models.viagem import Viagem
from flasgger import swag_from
from services.viagem_service import obter_ou_criar_viagem_ativa

coordenada_viagem_bp = Blueprint('view_coordenada_viagem', __name__)

@coordenada_viagem_bp.route('/create', methods=['POST'])
@swag_from("../docs/coordenada_viagem/create.yml")
def create_coordenada_viagem():
  data = request.get_json()
  latitude = data.get('latitude')
  longitude = data.get('longitude')
  mac = data.get('mac')
  
  try:
    criado_em = datetime.strptime(data.get('criado_em'), "%Y-%m-%d %H:%M:%S") - timedelta(hours=3)
  except (ValueError, TypeError):
    return jsonify({'status': 'error', 'message': 'Formato de data inválido.'}), 400

  try:
    veiculo = Veiculo.query.filter_by(mac_embarcado=mac).first()
    if not veiculo:
      return jsonify({'status': 'error', 'message': 'Veículo não encontrado para esse MAC.'}), 404

    viagem = obter_ou_criar_viagem_ativa(veiculo, criado_em)

    print("=== DEBUG GPS ===", {
        "mac": mac,
        "recebido": data.get("criado_em"),
        "ajustado": str(criado_em),
        "dia_semana": criado_em.weekday(),
        "trajetos": [(t.id, str(t.horario_inicio), str(t.horario_final)) for t in veiculo.trajetos]
    }, flush=True)
    
    if not viagem:
      # Faz commit caso o service tenha encerrado uma viagem antiga que estava pendente
      db.session.commit()
      return jsonify({
        'status': 'ignored',
        'message': 'Veículo fora do horário de trajeto programado.'
      }), 200

    coordenada_viagem = CoordenadaViagem(
      latitude=latitude,
      longitude=longitude,
      criado_em=criado_em,
      viagem_id=viagem.id,
      mac=mac
    )
    
    veiculo.status = "ativo"
    db.session.add(coordenada_viagem)
    db.session.commit()

    return jsonify({
      "status": "created",
      "viagem_id": viagem.id
    }), 201

  except Exception as e:
    db.session.rollback()
    return jsonify({'status': 'error', 'message': str(e)}), 500
  
@coordenada_viagem_bp.route('/get-all', methods=['GET'])
@swag_from("../docs/coordenada_viagem/list.yml")
def get_Coordenadas():
  """
  Rota para mostrar todos os pontos

  Método:
    Get

  Retorno:
    JSON listando todos os pontos
  """
  try:
    coordenadas = CoordenadaViagem.query.all()

  except Exception as e:
    return jsonify({
      'status':'error',
      'message':f'{str(e)}'
    }), 500
  
  resposta_json = {}

  for ponto in coordenadas:
    resposta_json[ponto.id] = {
      "latitude": ponto.latitude, 
      "longitude": ponto.longitude, 
      "criado_em": ponto.criado_em, 
      "viagem_id": ponto.viagem_id,
      "mac": ponto.mac
    }

  return jsonify({
    "status":"success",
    "data":resposta_json
  }), 200
