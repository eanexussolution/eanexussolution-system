# models.py
from datetime import datetime
from db import db  # ✅ importa a instância compartilhada, não sobrescreve


class ClienteAnamnese(db.Model):
    __tablename__ = 'clientes_anamnese'
    id = db.Column(db.Integer, primary_key=True)
    nome_completo = db.Column(db.String(150))
    sexo = db.Column(db.String(20))
    data_nascimento = db.Column(db.Date)
    idade = db.Column(db.Integer)
    peso = db.Column(db.Float)
    altura = db.Column(db.Float)
    cpf = db.Column(db.String(20))
    profissao = db.Column(db.String(100))
    endereco = db.Column(db.String(200))
    telefone = db.Column(db.String(20))
    email = db.Column(db.String(120))

    # Queixa principal
    evento_queixas = db.Column(db.String(200))
    area_afetada = db.Column(db.String(200))
    evento_marcante = db.Column(db.String(200))
    familia_parentesco = db.Column(db.String(200))
    queixa_cessou = db.Column(db.String(50))
    queixa_esta = db.Column(db.String(50))
    cabelo_queixa = db.Column(db.String(200))  # Armazene como string separada por vírgula
    usa_produtos = db.Column(db.String(200))

    # Histórico de Saúde Geral
    doenca_cronica = db.Column(db.String(300))  # Armazene como string separada por vírgula
    evento_medicamento = db.Column(db.String(300))
    intestino = db.Column(db.String(50))
    alergia = db.Column(db.String(200))  # Armazene como string separada por vírgula
    doença_neurologica = db.Column(db.String(200))
    doença_psiquico = db.Column(db.String(200))
    doença_tumores = db.Column(db.String(200))
    Contraceptico = db.Column(db.String(100))
    medicamento_continuo = db.Column(db.String(200))
    cirurgia_recente = db.Column(db.String(200))
    evento_gestante = db.Column(db.String(100))
    evento_lactante = db.Column(db.String(100))
    menstrual = db.Column(db.String(50))
    fluxo = db.Column(db.String(50))
    problemas_circulatorios = db.Column(db.String(200))  # Armazene como string separada por vírgula
    fuma = db.Column(db.String(10))
    alcool = db.Column(db.String(50))
    atividades_fisicas = db.Column(db.String(200))
    agua_suficiente = db.Column(db.String(50))
    tipo_pessoa = db.Column(db.String(50))
    evento_sono = db.Column(db.String(10))
    hora_sono = db.Column(db.String(50))
    sono_qualidade = db.Column(db.String(10))
    alimentacao = db.Column(db.String(200))  # Armazene como string separada por vírgula
    alimentos_cafe = db.Column(db.String(200))
    alimentos_almoco = db.Column(db.String(200))
    alimentos_jantar = db.Column(db.String(200))
    alimentos_lanches = db.Column(db.String(200))

    termo_consentimento = db.Column(db.String(50))
    data_preenchimento = db.Column(db.String(20))
    assinatura_cliente = db.Column(db.String(150))
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)

    analise = db.relationship('AnaliseTerapeuta', backref='cliente', uselist=False)

class AnaliseTerapeuta(db.Model):
    __tablename__ = 'analise_terapeuta'
    id = db.Column(db.Integer, primary_key=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes_anamnese.id'))
    observacoes_gerais = db.Column(db.Text)
    plano_tratamento = db.Column(db.Text)
    assinatura_terapeuta = db.Column(db.String(100))
    data_analise = db.Column(db.Date, default=datetime.utcnow)

    # Imagens (podem ser base64 ou blob)
    imagem1 = db.Column(db.LargeBinary)
    imagem2 = db.Column(db.LargeBinary)
    imagem3 = db.Column(db.LargeBinary)
    imagem4 = db.Column(db.LargeBinary)
    imagem5 = db.Column(db.LargeBinary)
    imagem6 = db.Column(db.LargeBinary)
    imagem7 = db.Column(db.LargeBinary)
    imagem8 = db.Column(db.LargeBinary)
    imagem9 = db.Column(db.LargeBinary)
