from datetime import datetime, timedelta, date
from config import db
from models.viagem import Viagem
from models.trajeto import Trajeto
from models.veiculo import Veiculo

TOLERANCIA_MINUTOS = 20

def _dentro_da_janela(trajeto: Trajeto, data_hora: datetime) -> bool:
    # 1. Verifica dia da semana (0 = Segunda, 6 = Domingo)
    dia_atual = str(data_hora.weekday())
    dias_permitidos = trajeto.dias_semana.split(',')
    if dia_atual not in dias_permitidos:
        return False

    # 2. Combina a data da coordenada com os horários do trajeto para comparar com margem
    dt_inicio = datetime.combine(data_hora.date(), trajeto.horario_inicio) - timedelta(minutes=TOLERANCIA_MINUTOS)
    dt_final = datetime.combine(data_hora.date(), trajeto.horario_final) + timedelta(minutes=TOLERANCIA_MINUTOS)

    return dt_inicio <= data_hora <= dt_final


def _encerrar_viagem(viagem: Viagem):
    viagem.status = 'finalizada'
    # Pega o horário da última coordenada registrada na viagem como horário final real
    if viagem.coordenadas:
        ultima_coord = max(viagem.coordenadas, key=lambda c: c.criado_em)
        viagem.horario_final = ultima_coord.criado_em.time()
    else:
        viagem.horario_final = datetime.now().time()
    db.session.add(viagem)


def obter_ou_criar_viagem_ativa(veiculo: Veiculo, data_hora_coordenada: datetime) -> Viagem | None:
    # 1. Verifica se já existe uma viagem ativa para este veículo
    viagem_ativa = Viagem.query.filter_by(
        veiculo_id=veiculo.id,
        status='ativa'
    ).first()

    if viagem_ativa:
        # Se for do mesmo dia e ainda estiver dentro da janela do trajeto, continua usando ela
        if viagem_ativa.data == data_hora_coordenada.date() and _dentro_da_janela(viagem_ativa.trajeto, data_hora_coordenada):
            return viagem_ativa
        else:
            # Se virou o dia ou o horário do trajeto já passou da tolerância, encerra a viagem anterior
            _encerrar_viagem(viagem_ativa)

    # 2. Busca entre os trajetos vinculados a ESTE veículo qual se encaixa no horário
    trajeto_encontrado = None
    for trajeto in veiculo.trajetos:
        if _dentro_da_janela(trajeto, data_hora_coordenada):
            trajeto_encontrado = trajeto
            break

    if not trajeto_encontrado:
        return None

    # 3. Cria a nova viagem automaticamente
    hora_coord = data_hora_coordenada.time()
    # Considera atraso se a primeira coordenada chegou mais de 5 min depois do início previsto
    limite_atraso = (datetime.combine(date.today(), trajeto_encontrado.horario_inicio) + timedelta(minutes=5)).time()

    nova_viagem = Viagem(
        data=data_hora_coordenada.date(),
        horario_inicio=hora_coord,
        status='ativa',
        veiculo_id=veiculo.id,
        trajeto_id=trajeto_encontrado.id,
        atrasou=hora_coord > limite_atraso
    )

    db.session.add(nova_viagem)
    db.session.flush() # Garante que nova_viagem.id esteja disponível imediatamente
    return nova_viagem
