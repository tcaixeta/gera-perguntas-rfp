#!/usr/bin/env python3
"""Valida o perguntas.json, confere as citações e gera os dois arquivos Excel.

Uso:
    python gerar_excel.py <perguntas.json> --extracao <pasta_de_trabalho> --saida <pasta_de_saida> [--sem-corte]

Gera:
    Perguntas_RFP_<Cliente>_INTERNO.xlsx        todos os campos + aba Cobertura
    Perguntas_RFP_<Cliente>_ENVIO_CLIENTE.xlsx  número, referência, pergunta e resposta em branco

Quando a RFP limita o número de perguntas, o arquivo de envio traz só as que cabem no limite, pela
ordem de relevância (o arquivo interno traz todas e marca quais ficaram fora). Use --sem-corte para
incluir todas no arquivo de envio.

As citações são conferidas contra a extração (inventario.json + extracao/) e, para páginas lidas
visualmente, contra as transcrições gravadas em <pasta_de_trabalho>/transcricoes/<Dn>.md.

Códigos de saída: 0 ok; 2 erro de validação; 3 citações não encontradas (use --aceitar-pendencias
somente para trechos de páginas lidas visualmente, que o script não tem como conferir).

Requer openpyxl. Tudo roda localmente.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

RELEVANCIAS = ["Crítica", "Alta", "Média", "Baixa"]
CATEGORIAS = [
    "Escopo e entregáveis",
    "Volumetria e dimensionamento",
    "Requisitos técnicos e arquitetura",
    "Segurança, privacidade e conformidade",
    "Níveis de serviço e penalidades",
    "Equipe, governança e operação",
    "Prazos, cronograma e transição",
    "Modelo comercial e precificação",
    "Condições contratuais e jurídicas",
    "Processo da RFP e avaliação",
    "Ambiente atual e responsabilidades do Cliente",
]
TIPOS_LACUNA = [
    "Informação ausente",
    "Anexo ou documento não fornecido",
    "Ambiguidade",
    "Contradição",
    "Requisito não verificável",
    "Premissa implícita",
    "Risco contratual ou comercial",
]
IMPACTOS = ["Técnico", "Comercial", "Contratual", "Prazo"]
SENSIBILIDADES = ["Nenhuma", "Reformulada", "Reter"]

COR_CABECALHO = "1F3864"
CORES_RELEVANCIA = {"Crítica": "F4B6B6", "Alta": "F8CBAD", "Média": "FFE699", "Baixa": "E2EFDA"}
CORES_SENSIBILIDADE = {"Reformulada": "DDEBF7", "Reter": "D9B3FF"}


def chave(texto: str) -> str:
    """Forma de comparação: sem acentos, minúsculas, só letras e dígitos separados por espaço."""
    texto = re.sub("['\u2018\u2019\u00b4`]", "", str(texto))  # apóstrofo reto e curvo valem o mesmo
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", sem_acento.lower()).strip()


def canonico(valor, opcoes: list[str]):
    """Aceita variações de acento e caixa e devolve o valor oficial da lista, ou None."""
    mapa = {chave(o): o for o in opcoes}
    return mapa.get(chave(valor or ""))


def slug(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "_", sem_acento).strip("_")[:50] or "Cliente"


def ordem_natural(texto: str) -> list:
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", str(texto))]


# ----------------------------------------------------------------------------- validação

AVISOS: list[str] = []  # alertas que não impedem a geração

_ABERTURAS = r"(poderiam|poderia|esta correto|estao corretos|solicita se|solicitamos|qual |quais |ha |existe )"
_VERBOS = r"(esclarecer|informar|indicar|confirmar|fornecer|detalhar|disponibilizar|apresentar|especificar|definir)"


def sinais_de_encadeamento(pergunta: str) -> list[str]:
    """Heurística: aponta sinais de mais de um pedido na mesma pergunta (olha só o trecho do pedido)."""
    sinais = []
    texto = pergunta.strip()
    if texto.count("?") > 1:
        sinais.append("mais de um '?'")
    if not texto.endswith("?"):
        sinais.append("não termina com '?'")
    plano = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower().replace("-", " ")
    inicios = [m.start() for m in re.finditer(rf"(?:(?<=[.!?;:]\s)|^){_ABERTURAS}", plano)]
    pedido = plano[inicios[-1]:] if inicios else plano
    for padrao, nome in ((r";\s+e\b", "'; e' no pedido"), (r"\bindicando\b", "'indicando'"),
                         (r"\binformando\b", "'informando'"), (r"\bbem como\b", "'bem como'"),
                         (r"\balem de\b", "'além de'"),
                         (rf"\be\s+(se\s+)?{_VERBOS}\b", "segundo verbo de pedido"),
                         (r"\be,\s+em caso (afirmativo|positivo|negativo)", "'e, em caso afirmativo'")):
        if re.search(padrao, pedido):
            sinais.append(f"possível pedido encadeado: {nome}")
    return sinais


def validar(dados: dict) -> list[str]:
    erros: list[str] = []
    if not str(dados.get("cliente", "")).strip():
        erros.append("Campo 'cliente' vazio.")
    documentos = dados.get("documentos") or []
    if not documentos:
        erros.append("Lista 'documentos' vazia: informe os documentos analisados.")
    ids = set()
    for d in documentos:
        # Documentos não recebidos (NR1, NR2...) não têm arquivo: o título faz as vezes do nome.
        if not d.get("arquivo") and d.get("titulo"):
            d["arquivo"] = d["titulo"]
        if not d.get("id") or not d.get("arquivo"):
            erros.append(f"Documento sem 'id' ou sem 'arquivo'/'titulo': {d}")
        ids.add(str(d.get("id")))
    perguntas = dados.get("perguntas") or []
    if not perguntas:
        erros.append("Lista 'perguntas' vazia.")
    regras = dados.get("regras_qa") or {}
    limite = regras.get("limite_perguntas")
    if limite is not None and not (isinstance(limite, int) and limite > 0):
        erros.append("'regras_qa.limite_perguntas' deve ser um inteiro positivo ou null.")

    for n, p in enumerate(perguntas, start=1):
        onde = f"Pergunta {n}"
        for campo, opcoes in (("relevancia", RELEVANCIAS), ("categoria", CATEGORIAS),
                              ("tipo_lacuna", TIPOS_LACUNA), ("sensibilidade", SENSIBILIDADES)):
            bruto = p.get(campo) or ("Nenhuma" if campo == "sensibilidade" else "")
            oficial = canonico(bruto, opcoes)
            if oficial is None:
                erros.append(f"{onde}: '{campo}' inválido ({bruto!r}). Valores aceitos: {', '.join(opcoes)}.")
            else:
                p[campo] = oficial
        impacto = p.get("impacto") or []
        if isinstance(impacto, str):
            impacto = [parte.strip() for parte in re.split(r"[,;/]", impacto) if parte.strip()]
        oficiais = [canonico(i, IMPACTOS) for i in impacto]
        if not impacto or None in oficiais:
            erros.append(f"{onde}: 'impacto' deve ter um ou mais de: {', '.join(IMPACTOS)}.")
        else:
            p["impacto"] = [i for i in IMPACTOS if i in oficiais]
        if str(p.get("documento", "")) not in ids:
            erros.append(f"{onde}: 'documento' ({p.get('documento')!r}) não está na lista 'documentos'.")
        for campo in ("pergunta", "justificativa", "premissa"):
            if not str(p.get(campo, "")).strip():
                erros.append(f"{onde}: campo '{campo}' vazio.")
        if not str(p.get("secao", "")).strip():
            erros.append(f"{onde}: campo 'secao' vazio (indique o item ou onde a informação seria esperada).")
        if p.get("sensibilidade") in ("Reformulada", "Reter") and not str(p.get("nota_sensibilidade", "")).strip():
            erros.append(f"{onde}: 'nota_sensibilidade' é obrigatória quando a sensibilidade é {p['sensibilidade']}.")
        pergunta = str(p.get("pergunta", "")).strip()
        internos = sorted({i for i in re.findall(r"\b(?:D|NR)\d+\b", pergunta) if i in ids})
        if internos:
            erros.append(f"{onde}: o texto da pergunta usa identificador interno ({', '.join(internos)}). "
                         f"O Cliente não conhece esses códigos: cite o nome do documento.")
        if re.search(r"\(a\)", pergunta) and re.search(r"\(b\)", pergunta):
            erros.append(f"{onde}: a pergunta está subdividida em alíneas (a), (b)... Escreva uma pergunta por "
                         f"questionamento, repetindo o contexto em cada uma.")
        sinais = sinais_de_encadeamento(pergunta)
        if sinais:
            AVISOS.append(f"{onde}: {'; '.join(sinais)}. Confira: cada linha deve trazer um único questionamento, "
                          f"em forma de pergunta, com o contexto repetido.")
        if pergunta and len(pergunta) < 25:
            erros.append(f"{onde}: pergunta curta demais para ser autossuficiente ({pergunta!r}).")
    return erros


# ----------------------------------------------------------------------------- citações

def _texto_de_busca(texto: str) -> str:
    """Normaliza um texto extraído para a busca de trechos (ignora marcadores, quebras e hifenização)."""
    texto = re.sub(r"\[\[[^\]]*\]\]", " ", texto)  # [[página N]], [[aba: X]]: citações podem cruzar páginas
    texto = re.sub(r"(?m)^\[L\d+\]", " ", texto)     # rótulo de linha das planilhas
    sem_hifenizacao = re.sub(r"-\s*\n\s*", "", texto)
    return chave(texto) + " \u0000 " + chave(sem_hifenizacao)


def carregar_extracao(pasta: Path | None) -> dict[str, dict]:
    """Devolve, por id de documento, o texto normalizado e se há páginas lidas visualmente."""
    if pasta is None:
        return {}
    inventario = pasta / "inventario.json"
    if not inventario.is_file():
        return {}
    base = {}
    for item in json.loads(inventario.read_text(encoding="utf-8")).get("documentos", []):
        caminho = Path(item.get("extracao", ""))
        if not caminho.is_file():
            caminho = pasta / "extracao" / caminho.name
        texto = caminho.read_text(encoding="utf-8") if caminho.is_file() else ""
        texto = re.sub(r"\A# D\d+:[^\n]*\n", "", texto)  # cabeçalho posto pelo extrator, não é do documento
        base[item["id"]] = {
            "texto": _texto_de_busca(texto),
            "visual": bool(item.get("leitura_visual")),
            "transcricao": "",
        }
    # Transcrições das páginas lidas visualmente: transcricoes/D4.md, transcricoes/D4__qualquer-nome.md
    pasta_transcricoes = pasta / "transcricoes"
    if pasta_transcricoes.is_dir():
        for arquivo in sorted(pasta_transcricoes.glob("*.md")) + sorted(pasta_transcricoes.glob("*.txt")):
            achado = re.match(r"(D\d+)", arquivo.name)
            if achado and achado.group(1) in base:
                base[achado.group(1)]["transcricao"] += " " + _texto_de_busca(arquivo.read_text(encoding="utf-8"))
    return base


def conferir_citacao(pergunta: dict, base: dict[str, dict]) -> tuple[str, str]:
    """Devolve (situação, detalhe). Situações: Sim, Sem trecho, Leitura visual, Não conferida, NÃO ENCONTRADO."""
    trecho = str(pergunta.get("trecho", "")).strip()
    if not trecho:
        return "Sem trecho", ""
    if not base:
        return "Não conferida", "extração não informada"
    documento_padrao = str(pergunta.get("documento"))
    problemas, visual, sem_transcricao, conferidos = [], False, False, 0
    for bloco in trecho.split("||"):
        bloco = bloco.strip()
        documento = documento_padrao
        prefixo = re.match(r"^(D\d+)\s*:\s*", bloco)
        if prefixo:
            documento, bloco = prefixo.group(1), bloco[prefixo.end():]
        alvo = base.get(documento)
        for segmento in re.split(r"\[\s*(?:\.\.\.|…)\s*\]", bloco):
            procurado = chave(segmento)
            if len(procurado) < 2:
                continue
            conferidos += 1
            if len(procurado) < 8:
                # Trechos curtos (um número, uma unidade) só valem como palavra inteira, para que
                # "200" não seja dado como encontrado dentro de "6200".
                if alvo and f" {procurado} " in f" {alvo['texto']} {alvo['transcricao']} ":
                    continue
                problemas.append(f"'{segmento.strip()}' não encontrado como valor isolado em {documento} "
                                 f"(cite números como aparecem na extração, por exemplo 6200 e não 6.200)")
                continue
            if alvo and procurado in alvo["texto"]:
                continue
            if alvo and alvo["transcricao"] and procurado in alvo["transcricao"]:
                visual = True
                continue
            em_outro = [d for d, conteudo in base.items() if procurado in conteudo["texto"]]
            if alvo and alvo["visual"] and not alvo["transcricao"] and not em_outro:
                visual = sem_transcricao = True
                continue
            resumo = segmento.strip()[:70]
            if em_outro:
                problemas.append(f"'{resumo}' não está em {documento}, mas está em {', '.join(em_outro)}")
            else:
                problemas.append(f"'{resumo}' não encontrado em {documento}")
    if problemas:
        return "NÃO ENCONTRADO", "; ".join(problemas)
    if visual and sem_transcricao:
        return "Leitura visual", "página lida visualmente e sem transcrição gravada; conferir contra o documento"
    if visual:
        return "Leitura visual", "confere com a transcrição; validar a transcrição contra a imagem da página"
    if conferidos == 0:
        return "Não conferida", "trecho sem conteúdo conferível"
    return "Sim", ""


# ----------------------------------------------------------------------------- planilhas

def estilos():
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    fino = Side(style="thin", color="BFBFBF")
    return {
        "cabecalho_fonte": Font(bold=True, color="FFFFFF", size=10),
        "cabecalho_fundo": PatternFill("solid", fgColor=COR_CABECALHO),
        "borda": Border(left=fino, right=fino, top=fino, bottom=fino),
        "quebra": Alignment(wrap_text=True, vertical="top"),
        "centro": Alignment(wrap_text=True, vertical="top", horizontal="center"),
        "fonte": Font(size=10),
        "titulo": Font(bold=True, size=14, color=COR_CABECALHO),
        "rotulo": Font(bold=True, size=10),
        "PatternFill": PatternFill,
    }


def escrever_tabela(aba, linha_cabecalho: int, colunas: list[tuple[str, int]], linhas: list[list], est: dict,
                    centralizadas: set[int] = frozenset()):
    from openpyxl.utils import get_column_letter
    for indice, (titulo, largura) in enumerate(colunas, start=1):
        celula = aba.cell(row=linha_cabecalho, column=indice, value=titulo)
        celula.font, celula.fill = est["cabecalho_fonte"], est["cabecalho_fundo"]
        celula.alignment, celula.border = est["centro"], est["borda"]
        aba.column_dimensions[get_column_letter(indice)].width = largura
    for deslocamento, valores in enumerate(linhas, start=1):
        for indice, valor in enumerate(valores, start=1):
            celula = aba.cell(row=linha_cabecalho + deslocamento, column=indice, value=valor)
            celula.font, celula.border = est["fonte"], est["borda"]
            celula.alignment = est["centro"] if indice in centralizadas else est["quebra"]
    ultima = get_column_letter(len(colunas))
    aba.auto_filter.ref = f"A{linha_cabecalho}:{ultima}{linha_cabecalho + max(len(linhas), 1)}"
    aba.freeze_panes = aba.cell(row=linha_cabecalho + 1, column=1)
    aba.page_setup.orientation = "landscape"
    aba.page_setup.fitToWidth = 1
    aba.page_setup.fitToHeight = 0
    aba.sheet_properties.pageSetUpPr.fitToPage = True


def gerar_interno(caminho: Path, dados: dict, perguntas: list[dict], nomes_doc: dict[str, str], limite):
    import openpyxl
    est = estilos()
    pasta = openpyxl.Workbook()
    aba = pasta.active
    aba.title = "Perguntas"
    colunas = [("ID", 8), ("Relevância", 11), ("Categoria", 22), ("Tipo de lacuna", 18), ("Impacto", 14),
               ("Documento", 24), ("Seção / Item", 14), ("Página", 8), ("Trecho citado", 42), ("Pergunta", 60),
               ("Justificativa / impacto na proposta", 45), ("Premissa se não houver resposta", 45),
               ("Sensibilidade", 13), ("Nota de sensibilidade", 34), ("Citação conferida", 14)]
    if limite:
        colunas.append(("Dentro do limite", 11))
    linhas = []
    for p in perguntas:
        linha = [p["id"], p["relevancia"], p["categoria"], p["tipo_lacuna"], ", ".join(p["impacto"]),
                 nomes_doc.get(str(p["documento"]), str(p["documento"])), str(p.get("secao", "")),
                 str(p.get("pagina", "") or ""), str(p.get("trecho", "") or ""), p["pergunta"],
                 p["justificativa"], p["premissa"], p["sensibilidade"], str(p.get("nota_sensibilidade", "") or ""),
                 p["citacao"] + (f" ({p['citacao_detalhe']})" if p["citacao_detalhe"] else "")]
        if limite:
            linha.append(p["dentro_limite"])
        linhas.append(linha)
    escrever_tabela(aba, 1, colunas, linhas, est, centralizadas={1, 2, 8, 13, 16})
    for deslocamento, p in enumerate(perguntas, start=2):
        aba.cell(row=deslocamento, column=2).fill = est["PatternFill"]("solid", fgColor=CORES_RELEVANCIA[p["relevancia"]])
        cor = CORES_SENSIBILIDADE.get(p["sensibilidade"])
        if cor:
            aba.cell(row=deslocamento, column=13).fill = est["PatternFill"]("solid", fgColor=cor)
        if p["citacao"] == "NÃO ENCONTRADO":
            aba.cell(row=deslocamento, column=15).fill = est["PatternFill"]("solid", fgColor="FF7C80")

    cob = pasta.create_sheet("Cobertura")
    cob.column_dimensions["A"].width = 34
    cob.column_dimensions["B"].width = 44
    cob.column_dimensions["C"].width = 16
    cob.column_dimensions["D"].width = 70
    linha = 1

    def titulo(texto: str):
        nonlocal linha
        cob.cell(row=linha, column=1, value=texto).font = est["titulo"] if linha == 1 else est["rotulo"]
        linha += 1

    def par(rotulo: str, valor):
        nonlocal linha
        cob.cell(row=linha, column=1, value=rotulo).font = est["rotulo"]
        celula = cob.cell(row=linha, column=2, value=valor)
        celula.alignment, celula.font = est["quebra"], est["fonte"]
        linha += 1

    titulo("Cobertura da análise")
    par("Cliente", dados.get("cliente", ""))
    par("RFP", dados.get("rfp", ""))
    par("Total de perguntas", len(perguntas))
    linha += 1
    titulo("Documentos analisados")
    for indice, cabecalho in enumerate(["ID", "Arquivo / título", "Leitura", "Observação"], start=1):
        celula = cob.cell(row=linha, column=indice, value=cabecalho)
        celula.font, celula.fill, celula.border = est["cabecalho_fonte"], est["cabecalho_fundo"], est["borda"]
    linha += 1
    for d in dados.get("documentos", []):
        nome = d.get("arquivo", "")
        if d.get("titulo") and d["titulo"] != nome:
            nome += f"\n{d['titulo']}"
        for indice, valor in enumerate([d.get("id", ""), nome, d.get("leitura", ""), d.get("observacao", "")], start=1):
            celula = cob.cell(row=linha, column=indice, value=valor)
            celula.alignment, celula.font, celula.border = est["quebra"], est["fonte"], est["borda"]
        linha += 1
    linha += 1
    titulo("Regras de esclarecimento da RFP")
    regras = dados.get("regras_qa") or {}
    par("Prazo para envio", regras.get("prazo") or "Não informado nos documentos")
    par("Canal", regras.get("canal") or "Não informado nos documentos")
    par("Formato ou template", regras.get("formato") or "Não informado nos documentos")
    par("Limite de perguntas", limite if limite else "Não há limite informado")
    if regras.get("observacoes"):
        par("Observações", regras["observacoes"])
    enviaveis = sum(1 for p in perguntas if p["sensibilidade"] != "Reter")
    if limite and enviaveis > limite:
        par("Atenção", f"Há {enviaveis} perguntas para envio e o limite é {limite}. A coluna 'Dentro do limite' "
                       f"marca as {limite} que constam do arquivo de envio: as priorizadas e, depois, as primeiras "
                       f"por relevância. Para incluir outra, marque 'priorizar_envio' no perguntas.json e gere de novo.")
    linha += 1
    for nome_bloco, campo, ordem in (("Perguntas por relevância", "relevancia", RELEVANCIAS),
                                    ("Perguntas por categoria", "categoria", CATEGORIAS),
                                    ("Perguntas por tipo de lacuna", "tipo_lacuna", TIPOS_LACUNA),
                                    ("Perguntas por sensibilidade", "sensibilidade", SENSIBILIDADES)):
        titulo(nome_bloco)
        contagem = Counter(p[campo] for p in perguntas)
        for item in ordem:
            if contagem.get(item):
                par(item, contagem[item])
        linha += 1
    temas = dados.get("temas_pendentes") or []
    if temas:
        titulo("Temas a verificar quando os documentos pendentes chegarem")
        for tema in temas:
            par("-", str(tema))
        linha += 1
    pendentes = [p for p in perguntas if p["citacao"] in ("NÃO ENCONTRADO", "Leitura visual", "Não conferida")]
    if pendentes:
        titulo("Citações a conferir manualmente")
        for p in pendentes:
            par(p["id"], f"{p['citacao']}: {p['citacao_detalhe']}")
    pasta.save(str(caminho))


def gerar_cliente(caminho: Path, dados: dict, perguntas: list[dict], titulos_doc: dict[str, str]):
    import openpyxl
    est = estilos()
    pasta = openpyxl.Workbook()
    aba = pasta.active
    aba.title = "Perguntas"
    aba.cell(row=1, column=1, value="Pedido de esclarecimentos").font = est["titulo"]
    for linha, (rotulo, valor) in enumerate([("Cliente:", dados.get("cliente", "")), ("RFP:", dados.get("rfp", "")),
                                             ("Proponente:", ""), ("Data:", "")], start=2):
        aba.cell(row=linha, column=1, value=rotulo).font = est["rotulo"]
        celula = aba.cell(row=linha, column=2, value=valor)
        celula.font = est["fonte"]
        aba.merge_cells(start_row=linha, start_column=2, end_row=linha, end_column=6)
    colunas = [("Nº", 12), ("Documento", 30), ("Seção / Item", 16), ("Página", 9), ("Pergunta", 80), ("Resposta", 60)]
    def sem_ids(texto: str) -> str:
        """Troca identificadores internos (D2, NR1) pelo título do documento."""
        return re.sub(r"\b(?:D|NR)\d+\b", lambda a: titulos_doc.get(a.group(0), a.group(0)), texto)

    linhas = [[p["id"], titulos_doc.get(str(p["documento"]), str(p["documento"])), sem_ids(str(p.get("secao", ""))),
               str(p.get("pagina", "") or ""), p["pergunta"], ""] for p in perguntas]
    escrever_tabela(aba, 7, colunas, linhas, est, centralizadas={1, 4})
    pasta.save(str(caminho))


# ----------------------------------------------------------------------------- principal

def main() -> int:
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except Exception:
            pass
    analisador = argparse.ArgumentParser(description="Gera os arquivos Excel do caderno de perguntas da RFP.")
    analisador.add_argument("perguntas_json")
    analisador.add_argument("--extracao", help="Pasta de trabalho com inventario.json e extracao/ (para conferir citações)")
    analisador.add_argument("--saida", required=True, help="Pasta onde gravar os arquivos Excel")
    analisador.add_argument("--sem-corte", action="store_true",
                            help="Inclui todas as perguntas no arquivo de envio, mesmo acima do limite da RFP")
    analisador.add_argument("--aceitar-pendencias", action="store_true",
                            help="Gera os arquivos mesmo com citações não encontradas (ficam destacadas)")
    args = analisador.parse_args()

    try:
        import openpyxl  # noqa: F401
    except ImportError:
        print("ERRO: openpyxl não está instalado. Instale com: pip install openpyxl")
        return 2

    dados = json.loads(Path(args.perguntas_json).read_text(encoding="utf-8-sig"))
    erros = validar(dados)
    if erros:
        print(f"ERRO: {len(erros)} problema(s) de validação no perguntas.json:")
        for erro in erros:
            print(f"  - {erro}")
        return 2

    if AVISOS:
        print(f"AVISOS ({len(AVISOS)}), a revisar antes de entregar:")
        for aviso in AVISOS:
            print(f"  - {aviso}")
    base = carregar_extracao(Path(args.extracao) if args.extracao else None)
    if args.extracao and not base:
        print(f"AVISO: inventario.json não encontrado em {args.extracao}; as citações não serão conferidas.")
    perguntas = dados["perguntas"]
    for p in perguntas:
        p["citacao"], p["citacao_detalhe"] = conferir_citacao(p, base)

    ordem_doc = {str(d["id"]): i for i, d in enumerate(dados["documentos"])}
    perguntas.sort(key=lambda p: (RELEVANCIAS.index(p["relevancia"]), ordem_doc.get(str(p["documento"]), 999),
                                  ordem_natural(p.get("secao", ""))))
    limite = (dados.get("regras_qa") or {}).get("limite_perguntas")
    for numero, p in enumerate(perguntas, start=1):
        p["id"] = f"P-{numero:03d}"
    # Vagas do limite: primeiro as marcadas com priorizar_envio, depois as demais, sempre por relevância.
    candidatas = [p for p in perguntas if p["sensibilidade"] != "Reter"]
    fila = [p for p in candidatas if p.get("priorizar_envio")] + [p for p in candidatas if not p.get("priorizar_envio")]
    dentro = {id(p) for p in (fila[:limite] if limite else fila)}
    for p in perguntas:
        if p["sensibilidade"] == "Reter":
            p["dentro_limite"] = "Retida"
        elif id(p) not in dentro:
            p["dentro_limite"] = "Não"
        else:
            p["dentro_limite"] = "Sim (priorizada)" if limite and p.get("priorizar_envio") else "Sim"

    nao_encontradas = [p for p in perguntas if p["citacao"] == "NÃO ENCONTRADO"]
    if nao_encontradas:
        print(f"CITAÇÕES NÃO ENCONTRADAS: {len(nao_encontradas)}")
        for p in nao_encontradas:
            print(f"  - [{p['documento']} {p.get('secao', '')}] {p['citacao_detalhe']}")
            print(f"    pergunta: {p['pergunta'][:110]}")
        if not args.aceitar_pendencias:
            print("\nCorrija os trechos (cópia literal do documento) ou a referência e rode novamente.")
            print("Nenhum arquivo foi gerado.")
            return 3

    nomes_doc = {str(d["id"]): f"{d['id']} - {d['arquivo']}" for d in dados["documentos"]}
    titulos_doc = {str(d["id"]): (d.get("titulo") or d["arquivo"]) for d in dados["documentos"]}
    saida = Path(args.saida).resolve()
    saida.mkdir(parents=True, exist_ok=True)
    nome = slug(str(dados.get("cliente_sigla") or dados["cliente"]))
    arquivo_interno = saida / f"Perguntas_RFP_{nome}_INTERNO.xlsx"
    arquivo_cliente = saida / f"Perguntas_RFP_{nome}_ENVIO_CLIENTE.xlsx"
    gerar_interno(arquivo_interno, dados, perguntas, nomes_doc, limite)
    enviaveis = [p for p in perguntas if p["sensibilidade"] != "Reter"]
    cortar = bool(limite) and len(enviaveis) > limite and not args.sem_corte
    para_envio = [p for p in enviaveis if p["dentro_limite"].startswith("Sim")] if cortar else enviaveis
    gerar_cliente(arquivo_cliente, dados, para_envio, titulos_doc)

    contagem = Counter(p["relevancia"] for p in perguntas)
    print(f"Perguntas: {len(perguntas)}  (" + ", ".join(f"{r}: {contagem.get(r, 0)}" for r in RELEVANCIAS) + ")")
    print(f"No arquivo de envio: {len(para_envio)}  |  Retidas: {len(perguntas) - len(enviaveis)}  |  "
          f"Reformuladas: {sum(1 for p in perguntas if p['sensibilidade'] == 'Reformulada')}")
    situacoes = Counter(p["citacao"] for p in perguntas)
    print("Citações: " + ", ".join(f"{s}: {q}" for s, q in situacoes.items()))
    if limite and len(enviaveis) > limite:
        fora = len(enviaveis) - limite
        if cortar:
            print(f"ATENÇÃO: a RFP limita a {limite} perguntas e há {len(enviaveis)} enviáveis. O arquivo de envio "
                  f"traz {limite} (as priorizadas e, depois, as primeiras por relevância); {fora} ficaram só na "
                  f"versão interna (coluna 'Dentro do limite' = Não).")
        else:
            print(f"ATENÇÃO: a RFP limita a {limite} perguntas e o arquivo de envio traz {len(enviaveis)} (--sem-corte).")
    print(f"\nInterno: {arquivo_interno}")
    print(f"Envio ao Cliente: {arquivo_cliente}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
