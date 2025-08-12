from flask import Flask, render_template, request, redirect, url_for
from db import db
import os
from datetime import datetime  # <-- Adicione esta linha
import csv
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
import tempfile

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///anamnese.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

from models import ClienteAnamnese

# Importações para ReportLab (geração de PDF)
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from datetime import datetime




# --- Configurações do Banco de Dados ---

# --------------------------------------

# Define uma chave secreta para segurança.
app.config['SECRET_KEY'] = os.environ.get('FLASK_SECRET_KEY', 'uma_chave_secreta_muito_segura_e_longa_aqui_1234567890')

# Define o nome do arquivo CSV onde os dados serão salvos
DATA_FILE = 'anamnese_data.csv'

# --- Configurações de E-mail ---
EMAIL_SENDER = os.environ.get('EMAIL_SENDER', 'espacoandrerincke@gmail.com')
EMAIL_PASSWORD = os.environ.get('EMAIL_PASSWORD', 'wlshuemxmgmltwab')
EMAIL_RECEIVER = os.environ.get('EMAIL_RECEIVER', 'espacoandrerincke@gmail.com')
SMTP_SERVER = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.environ.get('SMTP_PORT', 587))
# --------------------------------------------------------------------

def initialize_csv():
    # Cabeçalhos do CSV correspondentes aos campos do formulário
    headers = [
        "timestamp",
        "nome_completo",
        "sexo",
        "data_nascimento",
        "idade",
        "peso",
        "altura",
        "cpf",
        "profissao",
        "endereco",
        "telefone",
        "email",
        "doenca_cronica",        
        "evento_medicamento",
        "alergia",
        "diu",
        "problemas_circulatorios",
        "fuma",
        "alcool",
        "agua_suficiente",
        "atividade_fisica",
        "alimentacao", 
        "ansiosa_estressada",
        "sono_qualidade",
        "termo_consentimento",
        "data_preenchimento", 
        "assinatura_cliente",
    ]
    
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(headers)
        print("CSV inicializado/verificado com novos cabeçalhos.")
    else:
        with open(DATA_FILE, mode='r', newline='', encoding='utf-8') as file:
            reader = csv.reader(file)
            current_headers = next(reader, None)
            if current_headers != headers:
                print("ATENÇÃO: Os cabeçalhos do CSV existente não correspondem aos esperados.")
                print("Considere apagar 'anamnese_data.csv' e rodar o app novamente para recriar com os cabeçalhos corretos.")
            else:
                print("CSV verificado e cabeçalhos OK.")

def generate_pdf(data):
    print("DEBUG: Iniciando a geração do PDF.")
    temp_pdf_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    temp_pdf_filename = temp_pdf_file.name
    temp_pdf_file.close()

    doc = SimpleDocTemplate(temp_pdf_filename, pagesize=A4,
                            rightMargin=inch, leftMargin=inch,
                            topMargin=inch, bottomMargin=inch)
    styles = getSampleStyleSheet()
    story = []

    # Estilos customizados
    styles.add(ParagraphStyle(name='FormLabel', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, leading=12))
    styles.add(ParagraphStyle(name='FormValue', parent=styles['Normal'], fontName='Helvetica', fontSize=9, leading=12))
    styles.add(ParagraphStyle(name='FormQuestion', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, leading=14))
    styles.add(ParagraphStyle(name='FormSubQuestion', parent=styles['Normal'], fontName='Helvetica', fontSize=9, leading=12, leftIndent=20))
    styles.add(ParagraphStyle(name='SectionTitle', parent=styles['h2'], fontName='Helvetica-Bold', fontSize=14, leading=18, spaceAfter=10))
    styles.add(ParagraphStyle(name='Small', parent=styles['Normal'], fontSize=8, textColor=colors.grey))

    # Título e data
    story.append(Paragraph("Ficha de Anamnese - Terapia Capilar", styles['h1']))
    story.append(Spacer(1, 0.1 * inch)
                 )
    story.append(Paragraph(f"<b>Data de Preenchimento:</b> {data.get('timestamp', '')}", styles['FormLabel']))
    story.append(Spacer(1, 0.1 * inch))

    def add_field(label, value, style=styles['FormLabel']):
        processed_value = value.strip() if isinstance(value, str) else str(value).strip()
        if processed_value:
            story.append(Paragraph(f"<b>{label}:</b> <font name='Helvetica' size='9'>{processed_value}</font>", style))
            story.append(Spacer(1, 0.03 * inch))
        else:
            print(f"DEBUG PDF: Campo '{label}' vazio, não adicionado.")

    def add_conditional_field(question_key, explanation_key, question_text, explanation_text):
        main_answer = data.get(question_key, '').strip()
        add_field(question_text, main_answer)
        if main_answer == 'Sim':
            explanation = data.get(explanation_key, '').strip()
            if explanation:
                story.append(Paragraph(f"&#160;&#160;&#160;&#160;<i>{explanation_text}:</i> {explanation}", styles['FormSubQuestion']))
                story.append(Spacer(1, 0.03 * inch))
            else:
                print(f"DEBUG PDF: Campo condicional '{explanation_key}' está vazio.")

    # Section 1: Dados Pessoais
    story.append(Paragraph("1. Dados Pessoais", styles['SectionTitle']))
    add_field("Nome Completo", data.get('nome_completo', ''))
    add_field("Sexo", data.get('sexo', ''))
    add_field("Data de Nascimento", data.get('data_nascimento', ''))
    add_field("Idade", data.get('idade', ''))
    add_field("Peso", data.get('peso', ''))
    add_field("Altura", data.get('altura', ''))
    add_field("CPF", data.get('cpf', ''))
    add_field("Profissão", data.get('profissao', ''))
    add_field("Endereço", data.get('endereco', ''))
    add_field("Telefone", data.get('telefone', ''))
    add_field("E-mail", data.get('email', ''))

    # Section 2: Histórico de Saúde Geral
    story.append(Paragraph("2. Histórico de Saúde Geral", styles['SectionTitle']))
    add_field("Tem Doença Crônica?", data.get('doenca_cronica', ''))
    add_field("Usa Medicação Regular?", data.get('evento_medicamento', ''))
    add_field("Tem Alergias?", data.get('alergia', ''))
    add_field("Usa Diu?", data.get('diu', ''))
    add_field("Tem Problemas Circulatorios?", data.get('problemas_circulatorios', ''))
    add_field("Você Fuma?", data.get('fuma', ''))
    add_field("Faz Uso Bebidas Alcoólicas?", data.get('alcool', ''))
    add_field("Faz Ingestão de Água Suficiente?", data.get('agua_suficiente', ''))
    add_field("Faz Atividade Física?", data.get('atividade_fisica', ''))
    add_field("Em Sua Alimentação, você consome?", data.get('alimentacao', ''))
    add_field("Você Tem Ansiedade/Estresse", data.get('ansiosa_estressada', ''))
    add_field("Como é a Qualidade do Seu Sono", data.get('sono_qualidade', ''))

    # Section 5: Termo de Consentimento
    story.append(Paragraph("5. Termo de Consentimento", styles['SectionTitle']))
    story.append(Paragraph(
        "Declaro que todas as informações fornecidas nesta ficha são verdadeiras e completas. Fui devidamente informada (o) sobre a importância de fornecer dados precisos para a realização dos procedimentos de terapia capilar. Compreendo que a omissão de informações pode comprometer a segurança e os resultados do tratamento.",
        styles['Normal']
    ))
    story.append(Paragraph(
        "Autorizo o <b>Espaço André Rincke</b> a realizar os procedimentos acordados, após a avaliação de minha ficha de anamnese.",
        styles['Normal']
    ))
    story.append(Spacer(1, 0.2 * inch))
    add_field("Termo de Consentimento", data.get('termo_consentimento', ''))
    add_field("Data", data.get('data_preenchimento', ''))
    add_field("Assinatura da Cliente", data.get('assinatura_cliente', ''))
    story.append(Paragraph("<i>Ao digitar seu nome completo aqui, você concorda que esta é sua assinatura eletrônica.</i>", styles['Small']))
    
    try:
        doc.build(story)
        print(f"DEBUG: PDF gerado com sucesso em: {temp_pdf_filename}")
        return temp_pdf_filename
    except Exception as e:
        print(f"Erro ao gerar PDF: {e}")
        return None

def send_email(subject, body, to_email, attachment_path=None, client_full_name="Cliente Desconhecido"):
    print("DEBUG: Iniciando a função send_email.")
    msg = MIMEMultipart()
    msg['From'] = EMAIL_SENDER
    msg['To'] = to_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain', 'utf-8'))
    print("DEBUG: Corpo do email e cabeçalhos definidos.")

    if attachment_path:
        print(f"DEBUG: Tentando anexar PDF de: {attachment_path}")
        try:
            with open(attachment_path, "rb") as f:
                attach = MIMEApplication(f.read(), _subtype="pdf")
                client_name_formatted = client_full_name.replace(' ', '_').replace('/', '_') \
                                        .replace('\\', '_').replace(':', '_').replace('*', '_') \
                                        .replace('?', '_').replace('"', '_').replace('<', '_') \
                                        .replace('>', '_').replace('|', '_')
                current_date = datetime.now().strftime('%Y-%m-%d')
                attachment_filename = f"Ficha_Anamnese_{client_name_formatted}_{current_date}.pdf"
                attach.add_header('Content-Disposition', 'attachment', filename=attachment_filename)
                msg.attach(attach)
            print("DEBUG: PDF anexado com sucesso.")
        except Exception as e:
            print(f"Erro ao anexar PDF: {e}")
    
    try:
        print(f"DEBUG: Tentando conectar ao servidor SMTP: {SMTP_SERVER}:{SMTP_PORT}")
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            print("DEBUG: TLS iniciado.")
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            print("DEBUG: Login SMTP realizado com sucesso.")
            server.send_message(msg)
            print("DEBUG: E-mail enviado com sucesso pelo servidor SMTP.")
        print(f"E-mail enviado com sucesso para {to_email}")
    except Exception as e:
        print(f"Erro ao enviar e-mail: {e}")

@app.route('/')
def index():
    return redirect(url_for('terapeuta'))

@app.route('/submit', methods=['POST'])
def submit():
    if request.method == 'POST':
        print("DEBUG: Formulário submetido. Processando dados...")
        # Inicia um dicionário com os dados básicos
        data = request.form.to_dict()
        
        # Tratar os campos de checkboxes (que foram enviados como listas)
        data['doenca_cronica'] = ', '.join(request.form.getlist('doenca_cronica[]'))
        data['alergia'] = ', '.join(request.form.getlist('alergia[]'))
        data['problemas_circulatorios'] = ', '.join(request.form.getlist('problemas_circulatorios[]'))
        data['alimentacao'] = ', '.join(request.form.getlist('alimentacao[]'))
        
        # Timestamp
        data['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Debug dos dados processados
        print("\n--- Dados Processados ---")
        for key, value in data.items():
            print(f"Data['{key}']: '{value}'")
        print("--- Fim dos Dados ---\n")
        
        # Ordenando os dados para salvar no CSV, com base nos cabeçalhos
        ordered_data_values = [
            data.get('timestamp', ''),
            data.get('nome_completo', ''),
            data.get('sexo', ''),
            data.get('data_nascimento', ''),
            data.get('idade', ''),
            data.get('peso', ''),
            data.get('altura', ''),
            data.get('cpf', ''),
            data.get('profissao', ''),
            data.get('endereco', ''),
            data.get('telefone', ''),
            data.get('email', ''),
            data.get('doenca_cronica', ''),
            data.get('evento_medicamento', ''),
            data.get('alergia', ''),
            data.get('diu', ''),
            data.get('problemas_circulatorios', ''),
            data.get('fuma', ''),
            data.get('alcool', ''),
            data.get('agua_suficiente', ''),
            data.get('atividade_fisica', ''),
            data.get('alimentacao', ''),
            data.get('ansiosa_estressada', ''),
            data.get('sono_qualidade', ''),
            data.get('termo_consentimento', ''),
            data.get('data_preenchimento', ''),
            data.get('assinatura_cliente', '')
        ]
        
        print("DEBUG: Salvando dados no CSV...")
        try:
            with open(DATA_FILE, mode='a', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(ordered_data_values)
            print("DEBUG: Dados salvos no CSV.")
        except Exception as e:
            print(f"ERRO: Falha ao salvar dados no CSV: {e}")
        
        pdf_path = None
        try:
            print("DEBUG: Gerando PDF...")
            pdf_path = generate_pdf(data)
            
            subject = f"Nova Ficha de Anamnese de {data.get('nome_completo', 'Cliente Desconhecido')}"
            body = (
                "Uma nova ficha de anamnese foi preenchida. O PDF anexado contém todos os detalhes.\n\n"
                f"Nome: {data.get('nome_completo', '')}\n"
                f"Email: {data.get('email', '')}\n"
                f"Telefone: {data.get('telefone', '')}\n"
            )
            
            print("DEBUG: Enviando email...")
            send_email(subject, body, EMAIL_RECEIVER, attachment_path=pdf_path, client_full_name=data.get('nome_completo', 'Cliente'))
        except Exception as e:
            print(f"ERRO: Erro no processo de PDF/Email: {e}")
        finally:
            if pdf_path and os.path.exists(pdf_path):
                print(f"DEBUG: Excluindo arquivo PDF temporário: {pdf_path}")
                os.remove(pdf_path)
            else:
                print("DEBUG: Nenhum arquivo PDF temporário para excluir.")
        
        print("DEBUG: Processamento da submissão concluído.")
        
        # Salvar no banco de dados:
        novo_cliente = ClienteAnamnese(
            nome_completo=data.get('nome_completo', ''),
            sexo=data.get('sexo', ''),
            data_nascimento=data.get('data_nascimento', ''),
            idade=data.get('idade', ''),
            peso=data.get('peso', ''),
            altura=data.get('altura', ''),
            cpf=data.get('cpf', ''),
            profissao=data.get('profissao', ''),
            endereco=data.get('endereco', ''),
            telefone=data.get('telefone', ''),
            email=data.get('email', ''),
            evento_queixas=data.get('evento_queixas', ''),
            area_afetada=data.get('area_afetada', ''),
            evento_marcante=data.get('evento_marcante', ''),
            familia_parentesco=data.get('familia_parentesco', ''),
            queixa_cessou=data.get('queixa_cessou', ''),
            queixa_esta=data.get('queixa_esta', ''),
            cabelo_queixa=", ".join(data.get('cabelo_queixa', [])),
            usa_produtos=data.get('usa_produtos', ''),
            doenca_cronica=", ".join(data.get('doenca_cronica', [])),
            evento_medicamento=data.get('evento_medicamento', ''),
            intestino=data.get('intestino', ''),
            alergia=", ".join(data.get('alergia', [])),
            doença_neurologica=data.get('doença_neurologica', ''),
            doença_psiquico=data.get('doença_psiquico', ''),
            doença_tumores=data.get('doença_tumores', ''),
            Contraceptico=data.get('Contraceptico', ''),
            medicamento_continuo=data.get('medicamento_continuo', ''),
            cirurgia_recente=data.get('cirurgia_recente', ''),
            evento_gestante=data.get('evento_gestante', ''),
            evento_lactante=data.get('evento_lactante', ''),
            menstrual=data.get('menstrual', ''),
            fluxo=data.get('fluxo', ''),
            problemas_circulatorios=", ".join(data.get('problemas_circulatorios', [])),
            fuma=data.get('fuma', ''),
            alcool=data.get('alcool', ''),
            atividades_fisicas=data.get('atividades_fisicas', ''),
            agua_suficiente=data.get('agua_suficiente', ''),
            tipo_pessoa=data.get('tipo_pessoa', ''),
            evento_sono=data.get('evento_sono', ''),
            hora_sono=data.get('hora_sono', ''),
            sono_qualidade=data.get('sono_qualidade', ''),
            alimentacao=data.get('alimentacao', ''),
            alimentos_cafe=", ".join(data.get('alimentos_cafe', [])),
            alimentos_almoco=data.get('alimentos_almoco', ''),
            alimentos_jantar=data.get('alimentos_jantar', ''),
            alimentos_lanches=data.get('alimentos_lanches', ''),
            termo_consentimento=data.get('termo_consentimento', False),
            data_preenchimento=data.get('data_preenchimento', None),
            assinatura_cliente=data.get('assinatura_cliente', None),
            data_criacao=datetime.now()
        )


        db.session.add(novo_cliente)
        db.session.commit()

        return render_template('ficha_cliente.html')


@app.route('/ficha_cliente', methods=['GET'])
def ficha_cliente():
    return render_template('ficha_cliente.html')

@app.route('/clientes')
def listar_clientes():
    clientes = ClienteAnamnese.query.all()
    return render_template('listar_clientes.html', clientes=clientes)

@app.route('/terapeuta', methods=['GET', 'POST'])
@app.route('/terapeuta/<int:cliente_id>', methods=['GET', 'POST'])
def terapeuta(cliente_id=None):
    clientes = ClienteAnamnese.query.all()  # <-- Isso busca todos os clientes do banco
    cliente = None
    if cliente_id:
        cliente = ClienteAnamnese.query.get_or_404(cliente_id)
    elif request.method == 'GET' and request.args.get('cliente_id'):
        cliente = ClienteAnamnese.query.get_or_404(request.args.get('cliente_id'))
        cliente_id = cliente.id
    if request.method == 'POST' and cliente:
        # Salvar dados do terapeuta
        return redirect(url_for('listar_clientes'))
    return render_template('ficha_terapeuta.html', clientes=clientes, cliente=cliente)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

