from datetime import datetime, time

from config import db
from models.veiculo import Veiculo
from models.trajeto import Trajeto
from models.viagem import Viagem
from models.coordenada_viagem import CoordenadaViagem


def test_relacionamento_completo(app_test):
    # 1. Criar veículo
    veiculo = Veiculo(
        placa="ABC1234",
        tipo="Ônibus",
        modelo="Mercedes-Benz",
        mac_embarcado="AA:BB:CC:DD:EE:FF"
    )

    # 2. Criar trajeto planejado
    trajeto = Trajeto(
        nome="Centro - IFRN",
        horario_inicio=time(6, 30),
        horario_final=time(7, 15)
    )

    db.session.add_all([veiculo, trajeto])
    db.session.flush()

    # 3. Criar viagem associada ao veículo e trajeto
    viagem = Viagem(
        horario_inicio=time(6, 30),
        veiculo=veiculo,
        trajeto=trajeto
    )

    db.session.add(viagem)
    db.session.flush()

    # 4. Registrar uma coordenada GPS
    coordenada = CoordenadaViagem(
        latitude=-6.2500,
        longitude=-36.5160,
        criado_em=datetime(2026, 12, 10, 6, 35),
        mac=veiculo.mac_embarcado,
        viagem=viagem
    )

    db.session.add(coordenada)
    db.session.commit()

    # 5. Verificar persistência e relacionamentos
    viagem_recuperada = db.session.get(Viagem, viagem.id)

    assert viagem_recuperada is not None
    assert viagem_recuperada.veiculo.id == veiculo.id
    assert viagem_recuperada.trajeto.id == trajeto.id

    assert len(viagem_recuperada.coordenadas) == 1

    assert viagem_recuperada.coordenadas[0].latitude == -6.2500
    assert viagem_recuperada.coordenadas[0].longitude == -36.5160

    assert coordenada.viagem_id == viagem.id
