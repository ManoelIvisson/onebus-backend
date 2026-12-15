from datetime import time
from config import db
from models.veiculo import Veiculo
from models.trajeto import Trajeto
from models.viagem import Viagem
from models.coordenada_viagem import CoordenadaViagem

URL_CREATE_COORD = "/api/v1/coordenada-viagem/create" # Ajuste se o prefixo da sua blueprint for diferente


def test_ciclo_automatico_viagem_via_endpoint(app_test):
    client = app_test.test_client()

    # 1. Setup: Criar veículo e trajeto (segunda a sexta = "0,1,2,3,4")
    veiculo = Veiculo(
        placa="ABC1234",
        tipo="Ônibus",
        modelo="Mercedes-Benz",
        mac_embarcado="AA:BB:CC:DD:EE:FF"
    )

    trajeto = Trajeto(
        nome="Centro - IFRN",
        horario_inicio=time(6, 30),
        horario_final=time(7, 15),
        dias_semana="0,1,2,3,4"
    )

    # 2. Vincular veículo ao trajeto (tabela N:N trajeto_veiculo)
    trajeto.veiculos.append(veiculo)

    db.session.add_all([veiculo, trajeto])
    db.session.commit()

    # --- CENÁRIO A: 1ª coordenada dentro do horário deve CRIAR a viagem ---
    # Quinta-feira, 10/12/2026 às 06:35 local (09:35 UTC)
    payload_1 = {
        "mac": "AA:BB:CC:DD:EE:FF",
        "latitude": -6.2500,
        "longitude": -36.5160,
        "criado_em": "2026-12-10 09:35:00"
    }
    res1 = client.post(URL_CREATE_COORD, json=payload_1)
    print("ERRO RETORNADO:", res1.get_json())
    assert res1.status_code == 201

    viagens = Viagem.query.all()
    assert len(viagens) == 1
    viagem_dia_10 = viagens[0]
    assert viagem_dia_10.status == "ativa"
    assert viagem_dia_10.veiculo_id == veiculo.id
    assert viagem_dia_10.trajeto_id == trajeto.id
    assert len(viagem_dia_10.coordenadas) == 1

    # --- CENÁRIO B: 2ª coordenada na mesma janela deve REUTILIZAR a viagem ---
    payload_2 = {
        "mac": "AA:BB:CC:DD:EE:FF",
        "latitude": -6.2550,
        "longitude": -36.5200,
        "criado_em": "2026-12-10 09:42:00"
    }
    res2 = client.post(URL_CREATE_COORD, json=payload_2)
    assert res2.status_code == 201

    assert Viagem.query.count() == 1 # Não criou duplicata
    db.session.refresh(viagem_dia_10)
    assert len(viagem_dia_10.coordenadas) == 2

    # --- CENÁRIO C: Coordenada no dia seguinte deve FINALIZAR a anterior e ABRIR nova ---
    # Sexta-feira, 11/12/2026 às 06:32 local (09:32 UTC)
    payload_dia_seguinte = {
        "mac": "AA:BB:CC:DD:EE:FF",
        "latitude": -6.2500,
        "longitude": -36.5160,
        "criado_em": "2026-12-11 09:32:00"
    }
    res3 = client.post(URL_CREATE_COORD, json=payload_dia_seguinte)
    assert res3.status_code == 201

    assert Viagem.query.count() == 2

    db.session.refresh(viagem_dia_10)
    assert viagem_dia_10.status == "finalizada"
    assert viagem_dia_10.horario_final == time(6, 42) # Horário da última coord do dia 10

    viagem_dia_11 = Viagem.query.filter_by(status="ativa").first()
    assert viagem_dia_11 is not None
    assert viagem_dia_11.id != viagem_dia_10.id
    assert len(viagem_dia_11.coordenadas) == 1


def test_coordenada_fora_do_horario_nao_cria_viagem(app_test):
    client = app_test.test_client()

    veiculo = Veiculo(
        placa="XYZ9876",
        tipo="Van",
        modelo="Sprinter",
        mac_embarcado="11:22:33:44:55:66"
    )
    trajeto = Trajeto(
        nome="Rota Manhã",
        horario_inicio=time(6, 30),
        horario_final=time(7, 15),
        dias_semana="0,1,2,3,4"
    )
    trajeto.veiculos.append(veiculo)
    db.session.add_all([veiculo, trajeto])
    db.session.commit()

    # Envia coordenada às 15:00 local (18:00 UTC) - totalmente fora do horário
    payload_fora = {
        "mac": "11:22:33:44:55:66",
        "latitude": -6.2500,
        "longitude": -36.5160,
        "criado_em": "2026-12-10 18:00:00"
    }
    res = client.post(URL_CREATE_COORD, json=payload_fora)

    assert res.status_code == 200
    assert res.get_json()["status"] == "ignored"
    assert Viagem.query.count() == 0
    assert CoordenadaViagem.query.count() == 0
