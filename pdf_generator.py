import tempfile
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from models import FuncionarioResumo


def gerar_pdf_relatorio(funcionario: FuncionarioResumo) -> str:
    # Arquivo temporário com nome único (removido após o envio)
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as arquivo:
        path = arquivo.name

    doc = SimpleDocTemplate(path, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    title = f"Relatório de Funcionário: {funcionario.nome}"
    elements.append(Paragraph(title, styles["Title"]))
    elements.append(Spacer(1, 12))

    info = [
        f"<b>Nome:</b> {funcionario.nome}",
        f"<b>Cargo:</b> {funcionario.cargo}",
        f"<b>Departamento:</b> {funcionario.departamento}",
        f"<b>Horas extras (mês):</b> {funcionario.horas_extras_mes}",
        f"<b>Banco de horas:</b> {funcionario.banco_horas}",
        f"<b>Faltas no ano:</b> {funcionario.faltas_ano}",
        f"<b>Atrasos (mês):</b> {funcionario.atrasos_mes}",
        f"<b>Férias vencidas:</b> {'Sim' if funcionario.ferias_vencidas else 'Não'}",
        f"<b>Dias de férias disponíveis:</b> {funcionario.dias_ferias_disponiveis}",
        f"<b>Último afastamento:</b> {funcionario.ultimo_afastamento or 'Nenhum'}",
    ]

    for item in info:
        elements.append(Paragraph(item, styles["Normal"]))
        elements.append(Spacer(1, 6))

    doc.build(elements)
    return path
