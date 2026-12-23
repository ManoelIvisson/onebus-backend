from app import app
from config import db
from models.administrador import Administrador
from models.motorista import Motorista
from models.veiculo import Veiculo


def run_seed():
    with app.app_context():
        db.create_all()
        # 1. Administrador padrão
        cpf_admin = "00000000000"
        admin = Administrador.query.filter_by(cpf=cpf_admin).first()
        if not admin:
            admin = Administrador(
                cpf=cpf_admin,
                nome_completo="Administrador OneBus"
            )
            admin.set_senha("admin123")  # troque em produção
            db.session.add(admin)
            print("Admin criado com sucesso!")
        else:
            print("Admin já existe.")

        # 2. Motorista padrão
        cpf_motorista = "11111111111"
        motorista = Motorista.query.filter_by(cpf=cpf_motorista).first()
        if not motorista:
            motorista = Motorista(
                cpf=cpf_motorista,
                nome_completo="Motorista Teste",
                cnh="12345678900",
                status="ativo"
            )
            motorista.set_senha("motorista123")
            db.session.add(motorista)
            print("Motorista criado com sucesso!")
        else:
            print("Motorista já existe.")

        # 3. Veículo padrão (ajuste o mac_embarcado para o MAC real da sua Pico W)
        mac_pico = "28:CD:C1:0F:E8:3A"
        veiculo = Veiculo.query.filter_by(mac_embarcado=mac_pico).first()
        if not veiculo:
            veiculo = Veiculo(
                placa="ONE-2026",
                tipo="Ônibus",
                modelo="Mercedes-Benz OF-1519",
                mac_embarcado=mac_pico,
                status="inativo"
            )
            db.session.add(veiculo)
            print("Veículo criado com sucesso!")
        else:
            print("Veículo já existe.")

        db.session.commit()
        print("Seed finalizado!")


if __name__ == "__main__":
    run_seed()
