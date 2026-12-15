from datetime import time
from config import db
from models.veiculo import Veiculo
from models.trajeto import Trajeto
from models.viagem import Viagem

URL_TRAJETO = "/api/v1/trajeto"
URL_CREATE_COORD = "/api/v1/coordenada-viagem/create"


def test_vincular_veiculo_no_trajeto_e_criar_viagem_automatica(app_test):
    client = app_test.test_client()

    # 1. Cadastra o veículo no banco
    veiculo = Veiculo(
        placa="ABC1234",
        tipo="Ônibus",
        modelo="Mercedes-Benz",
        mac_embarcado="AA:BB:CC:DD:EE:FF"
    )
    db.session.add(veiculo)
    db.session.commit()

    # 2. Cria o trajeto VIA ENDPOINT passando veiculos_ids
    payload_trajeto = {
        "nome": "Jardim do Seridó",
        "horario_inicio": "21:10",
        "horario_final": "22:10",
        "veiculos_ids": [veiculo.id],
        "pontos": [
            {"latitude": -6.2449, "longitude": -36.5148, "e_origem": True, "e_destino": False},
            {"latitude": -6.2568, "longitude": -36.5089, "e_origem": False, "e_destino": True}
        ]
    }
    res_trajeto = client.post(f"{URL_TRAJETO}/create", json=payload_trajeto)
    assert res_trajeto.status_code == 201

    # 3. Valida no /get-all se o campo "veiculos" veio preenchido
    res_list = client.get(f"{URL_TRAJETO}/get-all")
    assert res_list.status_code == 200
    trajetos_data = res_list.get_json()["data"]
    assert len(trajetos_data) == 1
    assert "veiculos" in trajetos_data[0]
    assert len(trajetos_data[0]["veiculos"]) == 1
    assert trajetos_data[0]["veiculos"][0]["id"] == veiculo.id

    # 4. Simula o embarcado enviando coordenada às 21:15 local (00:15 UTC do dia seguinte)
    payload_gps = {
        "mac": "AA:BB:CC:DD:EE:FF",
        "latitude": -6.2450,
        "longitude": -36.5145,
        "criado_em": "2026-12-15 00:15:00"
    }
    res_coord = client.post(URL_CREATE_COORD, json=payload_gps)
    assert res_coord.status_code == 201
    assert res_coord.get_json()["status"] == "created"

    # Confirma que a viagem foi aberta para o veículo e trajeto certos
    viagem = Viagem.query.first()
    assert viagem is not None
    assert viagem.veiculo_id == veiculo.id
    assert viagem.trajeto_id == trajetos_data[0]["id"]


def test_trajeto_sem_veiculo_vinculado_ignora_coordenada(app_test):
    client = app_test.test_client()

    # 1. Cadastra veículo e trajeto, MAS NÃO vincula os dois
    veiculo = Veiculo(
        placa="XYZ9876",
        tipo="Van",
        modelo="Sprinter",
        mac_embarcado="11:22:33:44:55:66"
    )
    trajeto = Trajeto(
        nome="Rota Sem Veículo",
        horario_inicio=time(21, 10),
        horario_final=time(22, 10),
        dias_semana="0,1,2,3,4"
    )
    db.session.add_all([veiculo, trajeto])
    db.session.commit()

    # 2. Envia coordenada dentro do horário exato (21:15 local -> 00:15 UTC)
    payload_gps = {
        "mac": "11:22:33:44:55:66",
        "latitude": -6.2450,
        "longitude": -36.5145,
        "criado_em": "2026-12-15 00:15:00"
    }
    res_coord = client.post(URL_CREATE_COORD, json=payload_gps)

    # Deve retornar 200 (ignored) e não criar nenhuma viagem
    assert res_coord.status_code == 200
    assert res_coord.get_json()["status"] == "ignored"
    assert Viagem.query.count() == 0
