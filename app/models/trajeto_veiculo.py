from config import db
from sqlalchemy import Table, Column, ForeignKey

trajeto_veiculo = Table(
    'trajeto_veiculo',
    db.metadata,
    Column('trajeto_id', ForeignKey('trajeto.id'), primary_key=True),
    Column('veiculo_id', ForeignKey('veiculo.id'), primary_key=True)
)
