from sqlalchemy import null
from config import db
from datetime import datetime
from flask import Blueprint, request, jsonify, render_template
from models.viagem import Viagem
from models.veiculo import Veiculo
from models.trajeto import Trajeto

viagem_bp = Blueprint('view_viagem', __name__)

@viagem_bp.route('', methods=['POST'])
def cerate_viagem():
  """
  Rota para cadastrar uma viagem.
  """

  data = request.get_json()

  horario_inicio = data.get("horario_inicio")
  veiculo_id = data.get("veiculo_id")
  trajeto_id = data.get("trajeto_id")

  inicio = datetime.strptime(horario_inicio, "%H:%M").time()

  try:
    viagem = Viagem(
      horario_inicio = inicio,
      veiculo_id = veiculo_id,
      trajeto_id = trajeto_id
    )

    if veiculo_id:
      try:
        Veiculo.query.filter_by(id=veiculo_id).first()
      
      except Exception as e:
        return jsonify({
          'status':'error',
          'message':f'{str(e)}'
        }), 500

    if veiculo_id:
      try:
        Trajeto.query.filter_by(id=trajeto_id).first()
      
      except Exception as e:
        return jsonify({
          'status':'error',
          'message':f'{str(e)}'
        }), 500

    db.session.add(viagem)
    db.session.commit()
      
  except Exception as e:
    return jsonify({
      'status':'error',
      'message':f'{str(e)}'
    }), 500
  
  return jsonify({
    "status": "created"
  }), 201

@viagem_bp.route('/get/<int:id>', methods=['GET'])
def get_viagem(id):
  """
  Rota para pegar uma viagem por id.
  """
  
  try:
    viagem = Viagem.query.filter_by(id=id).first()
    if not viagem:
      return jsonify({
          'status':'error',
          'message': 'Viagem com o id informado não existe.'
        }), 404
  except Exception as e:
    return jsonify({
      'status':'error',
      'message':f'{str(e)}'
    }), 500
    
  return jsonify({
      "data": viagem.to_dict(incluir_coordenadas=True),
      "status": "success"
    }), 200

@viagem_bp.route('/trajeto/<int:trajeto_id>', methods=['GET'])
def get_viagens_por_trajeto(trajeto_id):
  """
  Retorna todas as viagens realizadas em um trajeto específico.
  """
  try:
    trajeto = Trajeto.query.get(trajeto_id)
    if not trajeto:
      return jsonify({
        'status': 'error',
        'message': 'Trajeto não encontrado.'
      }), 404

    viagens = (
      Viagem.query
      .filter_by(trajeto_id=trajeto_id)
      .order_by(Viagem.data.desc(), Viagem.horario_inicio.desc())
      .all()
    )

    resposta = []
    for v in viagens:
      # Monta a descrição do veículo e motorista vinculado (se houver)
      if v.veiculo:
        veiculo_label = f"{v.veiculo.modelo} - Placa {v.veiculo.placa}"
        motorista_label = (
          v.veiculo.motoristas[0].nome_completo
          if getattr(v.veiculo, 'motoristas', None) and len(v.veiculo.motoristas) > 0
          else "Não atribuído"
        )
      else:
        veiculo_label = "Veículo não identificado"
        motorista_label = "Não atribuído"

      # Ordena as coordenadas pelo timestamp para desenhar a linha na ordem certa
      coords_ordenadas = sorted(v.coordenadas, key=lambda c: c.criado_em)

      resposta.append({
        "id": v.id,
        "trajeto_id": v.trajeto_id,
        "data": v.data.strftime("%d/%m/%Y") if v.data else "--/--/----",
        "horario_inicio": v.horario_inicio.strftime("%H:%M") if v.horario_inicio else "--:--",
        "horario_final": v.horario_final.strftime("%H:%M") if v.horario_final else "Em andamento",
        "status": v.status,
        "atrasou": v.atrasou,
        "desviou": v.desviou,
        "veiculo": veiculo_label,
        "motorista": motorista_label,
        "coordenadas": [c.to_dict() for c in coords_ordenadas]
      })

    return jsonify({
      "status": "success",
      "data": resposta
    }), 200

  except Exception as e:
    return jsonify({
      'status': 'error',
      'message': str(e)
    }), 500
  
@viagem_bp.route('/get/coord/<int:id>', methods=['GET'])
def get_viagem_com_coordenadas(id):
  """
  Rota para pegar uma viagem com suas coordenadas por id.
  """
  
  try:
    viagem = Viagem.query.filter_by(id=id).first()
    if not viagem:
      return jsonify({
          'status':'error',
          'message': 'Viagem com o id informado não existe.'
        }), 404
  except Exception as e:
    return jsonify({
      'status':'error',
      'message':f'{str(e)}'
    }), 500
    
  return jsonify(
      viagem.to_dict(incluir_coordenadas=True),
    ), 200
