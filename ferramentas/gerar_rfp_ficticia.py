#!/usr/bin/env python3
"""Gera o pacote de RFP fictícia usado para testar a skill gera-perguntas-rfp.

O Cliente (Rede Hospitalar Vale das Araucárias, RHVA) e todos os dados são inventados.
O pacote tem lacunas, contradições e riscos plantados de propósito; o gabarito está em
testes/gabarito.json.

Uso:  python ferramentas/gerar_rfp_ficticia.py [pasta_de_saida]
Requer: PyMuPDF (fitz), python-docx e openpyxl.
"""
from __future__ import annotations

import sys
from pathlib import Path

import fitz
import openpyxl
from docx import Document
from docx.shared import Pt
from openpyxl.styles import Font, PatternFill

CSS = """
body { font-family: sans-serif; font-size: 10.5pt; line-height: 1.35; }
h1 { font-size: 15pt; margin-bottom: 4pt; }
h2 { font-size: 12pt; margin-top: 12pt; margin-bottom: 3pt; }
p { margin-top: 3pt; margin-bottom: 3pt; text-align: justify; }
table { border-collapse: collapse; margin-top: 4pt; }
td, th { border: 1px solid #444; padding: 3pt 6pt; font-size: 10pt; }
th { background-color: #ddd; }
.centro { text-align: center; }
"""


def html_para_pdf(html: str, caminho: Path) -> None:
    historia = fitz.Story(html=html, user_css=CSS)
    escritor = fitz.DocumentWriter(str(caminho))
    folha = fitz.paper_rect("a4")
    area = folha + (60, 60, -60, -60)
    continua = 1
    while continua:
        dispositivo = escritor.begin_page(folha)
        continua, _ = historia.place(area)
        historia.draw(dispositivo)
        escritor.end_page()
    escritor.close()


def pdf_para_escaneado(origem: Path, destino: Path, dpi: int = 150) -> None:
    """Converte cada página em imagem, simulando um documento digitalizado (sem camada de texto)."""
    fonte = fitz.open(str(origem))
    saida = fitz.open()
    for pagina in fonte:
        imagem = pagina.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY)
        nova = saida.new_page(width=pagina.rect.width, height=pagina.rect.height)
        nova.insert_image(nova.rect, stream=imagem.tobytes("jpeg", jpg_quality=70))
    saida.save(str(destino), deflate=True)
    saida.close()
    fonte.close()


EDITAL = """
<h1>REDE HOSPITALAR VALE DAS ARAUCÁRIAS (RHVA)</h1>
<p><b>RFP nº 014/2026 – Edital</b><br/>Contratação de serviços gerenciados de segurança cibernética</p>

<h2>1. Objeto</h2>
<p>1.1 A presente RFP tem por objeto a contratação de empresa especializada para a prestação de serviços
gerenciados de segurança cibernética, compreendendo Centro de Operações de Segurança (SOC), gestão de
vulnerabilidades, testes de intrusão e resposta a incidentes, conforme o Anexo I – Termo de Referência.</p>
<p>1.2 A adjudicação será global, a uma única proponente.</p>

<h2>2. Vigência</h2>
<p>2.1 O contrato terá vigência de 36 (trinta e seis) meses, contados da data de sua assinatura.</p>

<h2>3. Cronograma</h2>
<table>
<tr><th>Etapa</th><th>Data</th></tr>
<tr><td>Publicação da RFP</td><td>23/11/2026</td></tr>
<tr><td>Envio de pedidos de esclarecimento</td><td>até 04/12/2026, às 17h</td></tr>
<tr><td>Publicação das respostas</td><td>09/12/2026</td></tr>
<tr><td>Entrega das propostas</td><td>18/12/2026, às 18h</td></tr>
<tr><td>Apresentações técnicas</td><td>11 a 15/01/2027</td></tr>
<tr><td>Divulgação do resultado</td><td>29/01/2027</td></tr>
<tr><td>Início dos serviços</td><td>01/03/2027</td></tr>
</table>

<h2>4. Pedidos de esclarecimento</h2>
<p>4.1 Os pedidos de esclarecimento deverão ser enviados exclusivamente para o endereço
rfp014@rhva.example, utilizando o modelo constante do Anexo VI.</p>
<p>4.2 Cada proponente poderá encaminhar, no máximo, 40 (quarenta) perguntas.</p>
<p>4.3 As respostas serão consolidadas e compartilhadas com todas as proponentes, sem identificação da
autora de cada pergunta.</p>

<h2>5. Documentos que integram a RFP</h2>
<p>5.1 Integram esta RFP: Anexo I – Termo de Referência; Anexo II – Planilha de Preços; Anexo III – Minuta
de Contrato; Anexo IV – Current Environment Overview; Anexo V – Topologia de Rede; Anexo VI – Modelo para
Pedidos de Esclarecimento.</p>

<h2>6. Critérios de avaliação</h2>
<p>6.1 As propostas serão avaliadas pelos critérios de técnica e preço, com peso de 60% para a proposta
técnica e de 40% para a proposta comercial.</p>
<p>6.2 A nota técnica (NT) considerará a aderência ao Termo de Referência, a experiência da proponente, a
qualificação da equipe e a metodologia proposta.</p>
<p>6.3 A nota final será calculada pela fórmula NF = 0,7 × NT + 0,3 × NC, em que NC é a nota comercial.</p>

<h2>7. Entrega da proposta</h2>
<p>7.1 As propostas deverão ser entregues até as 18h do dia 15/12/2026, em formato PDF, redigidas em língua
portuguesa, em arquivos separados para a proposta técnica e para a proposta comercial.</p>
<p>7.2 A proposta deverá ter validade mínima de 120 (cento e vinte) dias, contados da data de sua entrega.</p>

<h2>8. Habilitação</h2>
<p>8.1 A proponente deverá apresentar atestados de capacidade técnica compatíveis com o objeto.</p>
<p>8.2 Não será admitida a participação em consórcio.</p>

<h2>9. Condições comerciais</h2>
<p>9.1 Os preços deverão ser cotados em reais, com todos os tributos inclusos, e serão fixos e
irreajustáveis durante toda a vigência do contrato.</p>
<p>9.2 Os pagamentos serão efetuados em 30 (trinta) dias após a apresentação da nota fiscal.</p>

<h2>10. Prova de conceito</h2>
<p>10.1 A RHVA poderá, a seu critério, solicitar a realização de prova de conceito às proponentes
finalistas.</p>

<h2>11. Disposições finais</h2>
<p>11.1 A RHVA reserva-se o direito de cancelar esta RFP a qualquer tempo, sem que caiba qualquer
indenização às proponentes.</p>
"""

MINUTA = """
<h1 class="centro">ANEXO III – MINUTA DE CONTRATO</h1>
<p class="centro">Contrato de prestação de serviços gerenciados de segurança cibernética</p>

<h2>CLÁUSULA 1ª – OBJETO</h2>
<p>1.1 O presente contrato tem por objeto a prestação, pela CONTRATADA, dos serviços descritos no Termo de
Referência, que integra este instrumento.</p>

<h2>CLÁUSULA 2ª – VIGÊNCIA</h2>
<p>2.1 O prazo de vigência deste contrato é de 24 (vinte e quatro) meses, contados da data de sua assinatura,
podendo ser prorrogado por acordo entre as partes.</p>

<h2>CLÁUSULA 4ª – PREÇO E PAGAMENTO</h2>
<p>4.1 Os pagamentos serão efetuados em 60 (sessenta) dias após o aceite da nota fiscal pela CONTRATANTE.</p>
<p>4.2 Os preços serão objeto de reajuste anual.</p>

<h2>CLÁUSULA 6ª – NÍVEIS DE SERVIÇO</h2>
<p>6.1 A CONTRATADA deverá iniciar o atendimento a incidentes críticos em até 30 (trinta) minutos, contados
da detecção.</p>

<h2>CLÁUSULA 7ª – PENALIDADES</h2>
<p>7.1 O descumprimento de qualquer nível de serviço sujeitará a CONTRATADA a multa de 10% (dez por cento) do
valor total do contrato, por ocorrência, de forma cumulativa.</p>

<h2>CLÁUSULA 9ª – RESPONSABILIDADE</h2>
<p>9.1 A CONTRATADA responderá de forma integral e ilimitada por quaisquer danos causados à CONTRATANTE ou a
terceiros, inclusive danos indiretos e lucros cessantes.</p>

<h2>CLÁUSULA 11ª – RESCISÃO</h2>
<p>11.1 A CONTRATANTE poderá rescindir o presente contrato a qualquer tempo, sem justa causa, mediante aviso
prévio de 15 (quinze) dias, sem que seja devida qualquer indenização à CONTRATADA.</p>

<h2>CLÁUSULA 12ª – PROTEÇÃO DE DADOS</h2>
<p>12.1 Os dados da CONTRATANTE, incluindo registros de eventos (logs), deverão ser armazenados e processados
exclusivamente em território nacional.</p>
<p>12.2 A CONTRATADA deverá notificar a CONTRATANTE sobre qualquer incidente envolvendo dados pessoais em até
2 (duas) horas após a ciência do fato.</p>

<h2>CLÁUSULA 13ª – PROPRIEDADE INTELECTUAL</h2>
<p>13.1 Pertencerão à CONTRATANTE todos os artefatos, ferramentas, regras de detecção e metodologias
utilizados na prestação dos serviços, inclusive os preexistentes de titularidade da CONTRATADA.</p>

<h2>CLÁUSULA 14ª – SEGURO</h2>
<p>14.1 A CONTRATADA deverá manter, durante toda a vigência, seguro de responsabilidade cibernética.</p>

<h2>CLÁUSULA 15ª – FORO</h2>
<p>15.1 Fica eleito o foro da Comarca de Curitiba, Estado do Paraná.</p>
"""

AMBIENTE = """
<h1>RHVA – Annex IV: Current Environment Overview</h1>
<p><i>Prepared by RHVA's IT Infrastructure team. Informational only.</i></p>

<h2>1. Sites</h2>
<p>RHVA operates two data centers (Curitiba and Londrina) and nine care units in the State of Paraná.</p>

<h2>2. SIEM platform</h2>
<p>RHVA currently uses LogVault SIEM 7.2, delivered as SaaS and hosted in the vendor's cloud region in
Virginia (USA). The subscription is licensed for 2,500 events per second (EPS) and expires on 31 March 2027.
Ingestion frequently exceeds the licensed capacity. Actual average and peak EPS have not been measured.</p>

<h2>3. Endpoints and EDR</h2>
<p>There are approximately 5,100 managed endpoints. The EDR agent is deployed on about 60% of them; the
remainder still runs a legacy antivirus product.</p>

<h2>4. Cloud</h2>
<p>Workloads run on AWS (3 accounts) and Microsoft Azure (1 tenant). A Google Cloud pilot is planned for
2027.</p>

<h2>5. Connected medical devices</h2>
<p>Around 1,200 connected medical devices are in use. They are not inventoried in the CMDB, and many of them
cannot run security agents.</p>

<h2>6. Current monitoring provider</h2>
<p>Security monitoring is currently provided by a third party during business hours only (8x5). That contract
ends on 28 February 2027. No runbooks or detection use cases have been documented.</p>

<h2>7. Alert volume</h2>
<p>The SIEM generates about 18,000 alerts per month. Confirmed incidents are not tracked.</p>

<h2>8. IT service management</h2>
<p>Tickets are handled in the HelpOne service desk tool. No API documentation is available.</p>

<h2>9. Remote access for vendors</h2>
<p>Vendor access is granted through VPN with multi-factor authentication. Approval and provisioning of vendor
accounts may take up to 20 business days.</p>

<h2>10. Network</h2>
<p>For the network diagram, see Annex V.</p>
"""


def gerar_termo_de_referencia(caminho: Path) -> None:
    doc = Document()
    doc.styles["Normal"].font.size = Pt(10.5)
    doc.add_heading("Anexo I – Termo de Referência", level=0)
    doc.add_paragraph("RFP nº 014/2026 – Serviços gerenciados de segurança cibernética")

    def secao(titulo: str, itens: list[str]) -> None:
        doc.add_heading(titulo, level=1)
        for item in itens:
            doc.add_paragraph(item)

    secao("1. Contexto", [
        "1.1 A Rede Hospitalar Vale das Araucárias (RHVA) busca elevar a maturidade de sua operação de segurança "
        "cibernética, abrangendo todas as suas unidades.",
        "1.2 Os serviços deverão ser prestados em conformidade com este Termo de Referência e com a Minuta de Contrato.",
    ])
    secao("2. Centro de Operações de Segurança (SOC)", [
        "2.1 A CONTRATADA deverá prover serviço de monitoramento, detecção, triagem e resposta a incidentes de "
        "segurança em regime 24x7x365.",
        "2.2 Deverão ser monitorados todos os ativos críticos da RHVA, incluindo, mas não se limitando a, "
        "servidores, firewalls, estações de trabalho, equipamentos médicos conectados e ambientes de nuvem.",
        "2.3 O ambiente da RHVA conta com aproximadamente 4.500 endpoints.",
        "2.4 A CONTRATADA deverá operar a plataforma SIEM atualmente em uso pela RHVA.",
        "2.5 A CONTRATADA deverá operar a solução de EDR.",
        "2.6 A solução deve ser robusta, escalável e de alta disponibilidade.",
        "2.7 O serviço deverá oferecer suporte a todos os ambientes de nuvem da RHVA.",
        "2.8 Os registros de eventos deverão ser retidos pelo período exigido pela legislação.",
        "2.9 A CONTRATADA deverá realizar a integração com os sistemas legados da RHVA, ferramenta de ITSM etc.",
    ])
    secao("3. Gestão de vulnerabilidades", [
        "3.1 A CONTRATADA deverá realizar varreduras periódicas de vulnerabilidades em todo o ambiente.",
        "3.2 A CONTRATADA será responsável pela correção das vulnerabilidades identificadas.",
    ])
    secao("4. Testes de intrusão", [
        "4.1 A CONTRATADA deverá realizar testes de intrusão periódicos nas aplicações críticas da RHVA.",
    ])
    secao("5. Resposta a incidentes", [
        "5.1 A resposta a incidentes será ilimitada, incluindo atuação presencial e análise forense, sem custo "
        "adicional para a RHVA.",
    ])
    doc.add_heading("6. Níveis de serviço", level=1)
    doc.add_paragraph("6.1 A CONTRATADA deverá cumprir os níveis de serviço abaixo.")
    tabela = doc.add_table(rows=1, cols=2)
    tabela.style = "Table Grid"
    tabela.rows[0].cells[0].text = "Indicador"
    tabela.rows[0].cells[1].text = "Meta"
    for indicador, meta in [
        ("Início do atendimento a incidentes críticos", "até 15 (quinze) minutos"),
        ("Resolução de incidentes críticos", "até 4 (quatro) horas"),
        ("Atendimento aos demais incidentes", "tempo de resposta adequado"),
        ("Disponibilidade do serviço", "99,9%"),
    ]:
        linha = tabela.add_row().cells
        linha[0].text = indicador
        linha[1].text = meta
    secao("7. Equipe", [
        "7.1 A CONTRATADA deverá manter equipe dedicada, alocada presencialmente nas dependências da RHVA em Curitiba.",
        "7.2 A equipe deverá ser composta por profissionais certificados.",
        "7.3 Os serviços poderão ser prestados remotamente, a partir do SOC da CONTRATADA.",
    ])
    secao("8. Relatórios", [
        "8.1 A CONTRATADA deverá emitir relatórios mensais e sob demanda, sem limite de solicitações.",
    ])
    secao("9. Transição", [
        "9.1 A CONTRATADA deverá assumir integralmente a operação em até 30 (trinta) dias após a assinatura do contrato.",
    ])
    secao("10. Crescimento do ambiente", [
        "10.1 O crescimento do ambiente da RHVA durante a vigência não ensejará custo adicional.",
    ])
    secao("11. Obrigações da RHVA", [
        "11.1 A RHVA fornecerá os acessos necessários à prestação dos serviços.",
    ])
    secao("12. Proteção de dados", [
        "12.1 A CONTRATADA deverá cumprir a Lei Geral de Proteção de Dados (LGPD).",
    ])
    doc.save(str(caminho))


def gerar_planilha_de_precos(caminho: Path) -> None:
    pasta = openpyxl.Workbook()
    precos = pasta.active
    precos.title = "Preços"
    precos["A1"] = "Anexo II – Planilha de Preços – RFP nº 014/2026"
    precos["A1"].font = Font(bold=True, size=12)
    cabecalho = ["Item", "Descrição", "Unidade", "Quantidade", "Preço unitário (R$)", "Preço total (R$)"]
    for coluna, texto in enumerate(cabecalho, start=1):
        celula = precos.cell(row=3, column=coluna, value=texto)
        celula.font = Font(bold=True)
        celula.fill = PatternFill("solid", fgColor="DDDDDD")
    itens = [
        (1, "Implantação e transição", "parcela única", 1),
        (2, "Monitoramento SOC 8x5", "mês", 36),
        (3, "Gestão de vulnerabilidades", "mês", 36),
        (4, "Testes de intrusão", "teste", None),
        (5, "Resposta a incidentes", "hora", 200),
        (6, "Licenças de EDR", "endpoint", 6200),
    ]
    for deslocamento, (item, descricao, unidade, quantidade) in enumerate(itens):
        linha = 4 + deslocamento
        precos.cell(row=linha, column=1, value=item)
        precos.cell(row=linha, column=2, value=descricao)
        precos.cell(row=linha, column=3, value=unidade)
        precos.cell(row=linha, column=4, value=quantidade)
        precos.cell(row=linha, column=6, value=f"=D{linha}*E{linha}")
    precos["B10"] = "TOTAL"
    precos["B10"].font = Font(bold=True)
    precos["F10"] = "=SUM(F4:F9)"
    precos["A12"] = "Valores em reais, com todos os tributos inclusos."
    for coluna, largura in zip("ABCDEF", (8, 34, 16, 14, 20, 20)):
        precos.column_dimensions[coluna].width = largura

    inventario = pasta.create_sheet("Inventário")
    inventario["A1"] = "Inventário de referência"
    inventario["A1"].font = Font(bold=True)
    for linha, (tipo, quantidade) in enumerate([("Tipo de ativo", "Quantidade"), ("Servidores", 380),
                                               ("Endpoints", 6200), ("Firewalls", 14)], start=3):
        inventario.cell(row=linha, column=1, value=tipo)
        inventario.cell(row=linha, column=2, value=quantidade)
    inventario.column_dimensions["A"].width = 24

    rascunho = pasta.create_sheet("Rascunho")
    rascunho["A1"] = "Base anterior (2024) – não utilizar"
    rascunho["A2"] = "Endpoints"
    rascunho["B2"] = 4500
    rascunho.sheet_state = "hidden"
    pasta.save(str(caminho))


def main() -> int:
    destino = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "testes" / "rfp-ficticia"
    destino.mkdir(parents=True, exist_ok=True)
    html_para_pdf(EDITAL, destino / "01_Edital_RFP_014-2026.pdf")
    gerar_termo_de_referencia(destino / "02_Anexo_I_Termo_de_Referencia.docx")
    gerar_planilha_de_precos(destino / "03_Anexo_II_Planilha_de_Precos.xlsx")
    temporario = destino / "_minuta_texto.pdf"
    html_para_pdf(MINUTA, temporario)
    pdf_para_escaneado(temporario, destino / "04_Anexo_III_Minuta_de_Contrato_digitalizada.pdf")
    temporario.unlink()
    html_para_pdf(AMBIENTE, destino / "05_Annex_IV_Current_Environment_Overview.pdf")
    for arquivo in sorted(destino.iterdir()):
        print(f"{arquivo.name}  ({arquivo.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
