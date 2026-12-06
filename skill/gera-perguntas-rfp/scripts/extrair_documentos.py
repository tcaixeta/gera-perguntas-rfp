#!/usr/bin/env python3
"""Extrai o texto dos documentos de uma RFP para leitura e conferência de citações.

Uso:
    python extrair_documentos.py <arquivos-ou-pastas...> --saida <pasta_de_trabalho>

Gera, dentro da pasta de trabalho:
    extracao/<Dn>__<nome>.md   texto de cada documento, com marcadores de página, aba ou slide
    paginas/<Dn>/...           imagens das páginas sem texto extraível (para leitura visual)
    inventario.json            lista dos documentos, com as páginas que exigem leitura visual

Tudo roda localmente. Nenhum conteúdo é enviado para fora da máquina.

Formatos: PDF, DOCX, XLSX/XLSM, PPTX, TXT, MD, CSV, HTML, imagens e ZIP.
Dependências opcionais: PyMuPDF (PDF, com renderização de páginas), pypdf (PDF, só texto),
openpyxl (planilhas). DOCX e PPTX usam apenas a biblioteca padrão.
"""
from __future__ import annotations

import argparse
import html.parser
import json
import re
import shutil
import sys
import unicodedata
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

EXT_IMAGEM = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp", ".gif"}
EXT_TEXTO = {".txt", ".md", ".csv", ".tsv", ".log"}
EXT_SEM_SUPORTE = {".doc", ".xls", ".ppt", ".rtf", ".odt", ".ods", ".odp", ".msg", ".eml", ".pages", ".numbers"}
MIN_CARACTERES_PAGINA = 40  # abaixo disso, a página é tratada como imagem


def slug(texto: str, limite: int = 60) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    limpo = re.sub(r"[^A-Za-z0-9._-]+", "_", sem_acento).strip("_")
    return limpo[:limite] or "documento"


def ler_texto_simples(caminho: Path) -> str:
    dados = caminho.read_bytes()
    for codificacao in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return dados.decode(codificacao)
        except UnicodeDecodeError:
            continue
    return dados.decode("utf-8", errors="replace")


# ----------------------------------------------------------------------------- PDF

def extrair_pdf(caminho: Path, pasta_paginas: Path, dpi: int) -> dict:
    resultado = {"texto": "", "unidades": 0, "leitura_visual": [], "ocr_local": [], "observacoes": []}
    try:
        import fitz  # PyMuPDF
    except ImportError:
        fitz = None

    if fitz is None:
        try:
            from pypdf import PdfReader
        except ImportError:
            resultado["observacoes"].append(
                "Sem PyMuPDF nem pypdf: o PDF não foi extraído. Leia o arquivo diretamente."
            )
            return resultado
        leitor = PdfReader(str(caminho))
        partes = []
        for numero, pagina in enumerate(leitor.pages, start=1):
            texto = (pagina.extract_text() or "").strip()
            partes.append(f"[[página {numero}]]\n{texto}\n")
            if len(texto) < MIN_CARACTERES_PAGINA:
                resultado["leitura_visual"].append({"pagina": numero, "imagem": None})
        resultado["texto"] = "\n".join(partes)
        resultado["unidades"] = len(leitor.pages)
        if resultado["leitura_visual"]:
            resultado["observacoes"].append(
                "Há páginas sem texto e o PyMuPDF não está instalado para renderizá-las: "
                "leia essas páginas diretamente no PDF."
            )
        return resultado

    doc = fitz.open(str(caminho))
    if doc.needs_pass:
        resultado["observacoes"].append("PDF protegido por senha: não foi possível ler.")
        return resultado
    tem_tesseract = shutil.which("tesseract") is not None
    partes = []
    for indice in range(doc.page_count):
        pagina = doc[indice]
        numero = indice + 1
        texto = pagina.get_text("text", sort=True).strip()
        if len(texto) >= MIN_CARACTERES_PAGINA:
            partes.append(f"[[página {numero}]]\n{texto}\n")
            continue
        tem_conteudo_grafico = bool(pagina.get_images(full=True)) or bool(pagina.get_drawings())
        if not tem_conteudo_grafico:
            partes.append(f"[[página {numero}]]\n{texto or '(página em branco)'}\n")
            continue
        pasta_paginas.mkdir(parents=True, exist_ok=True)
        imagem = pasta_paginas / f"p-{numero:03d}.png"
        pagina.get_pixmap(dpi=dpi).save(str(imagem))
        texto_ocr = ""
        if tem_tesseract:
            try:
                tp = pagina.get_textpage_ocr(language="por+eng", dpi=200, full=True)
                texto_ocr = pagina.get_text("text", textpage=tp, sort=True).strip()
            except Exception:  # OCR local indisponível ou sem os idiomas instalados
                texto_ocr = ""
        if len(texto_ocr) >= MIN_CARACTERES_PAGINA:
            partes.append(f"[[página {numero} — OCR local, conferir com a imagem]]\n{texto_ocr}\n")
            resultado["ocr_local"].append(numero)
        else:
            partes.append(
                f"[[página {numero} — SEM TEXTO EXTRAÍVEL: ler a imagem {imagem.name}]]\n"
            )
        resultado["leitura_visual"].append({"pagina": numero, "imagem": str(imagem)})
    resultado["texto"] = "\n".join(partes)
    resultado["unidades"] = doc.page_count
    doc.close()
    return resultado


# ----------------------------------------------------------------------------- DOCX

def _romano(n: int) -> str:
    pares = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
             (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    saida = ""
    for valor, letra in pares:
        while n >= valor:
            saida += letra
            n -= valor
    return saida


def _formatar_contador(n: int, formato: str) -> str:
    if formato in ("lowerLetter", "upperLetter"):
        letras = ""
        while n > 0:
            n, resto = divmod(n - 1, 26)
            letras = chr(97 + resto) + letras
        return letras.upper() if formato == "upperLetter" else letras
    if formato == "lowerRoman":
        return _romano(n).lower()
    if formato == "upperRoman":
        return _romano(n)
    if formato == "decimalZero":
        return f"{n:02d}"
    return str(n)


class NumeracaoDocx:
    """Reconstrói a numeração automática do Word (itens 1, 1.1, a), I...)."""

    def __init__(self, pacote: zipfile.ZipFile):
        self.niveis: dict[str, dict[int, dict]] = {}   # abstractNumId -> nível -> definição
        self.num_para_abstrato: dict[str, str] = {}
        self.inicio_por_num: dict[tuple[str, int], int] = {}
        self.contadores: dict[str, list[int | None]] = {}
        self.estilo_num: dict[str, tuple[str, int]] = {}  # styleId -> (numId, nível)
        self.estilo_nome: dict[str, str] = {}
        self._carregar(pacote)

    def _carregar(self, pacote: zipfile.ZipFile) -> None:
        nomes = set(pacote.namelist())
        if "word/numbering.xml" in nomes:
            raiz = ET.fromstring(pacote.read("word/numbering.xml"))
            for abstrato in raiz.findall(f"{W}abstractNum"):
                ident = abstrato.get(f"{W}abstractNumId")
                niveis = {}
                for nivel in abstrato.findall(f"{W}lvl"):
                    indice = int(nivel.get(f"{W}ilvl", "0"))
                    fmt = nivel.find(f"{W}numFmt")
                    texto = nivel.find(f"{W}lvlText")
                    inicio = nivel.find(f"{W}start")
                    estilo = nivel.find(f"{W}pStyle")
                    niveis[indice] = {
                        "fmt": fmt.get(f"{W}val") if fmt is not None else "decimal",
                        "texto": texto.get(f"{W}val") if texto is not None else f"%{indice + 1}.",
                        "inicio": int(inicio.get(f"{W}val", "1")) if inicio is not None else 1,
                        "estilo": estilo.get(f"{W}val") if estilo is not None else None,
                    }
                self.niveis[ident] = niveis
            for num in raiz.findall(f"{W}num"):
                ident = num.get(f"{W}numId")
                ref = num.find(f"{W}abstractNumId")
                if ref is not None:
                    self.num_para_abstrato[ident] = ref.get(f"{W}val")
                for sobrescrita in num.findall(f"{W}lvlOverride"):
                    indice = int(sobrescrita.get(f"{W}ilvl", "0"))
                    inicio = sobrescrita.find(f"{W}startOverride")
                    if inicio is not None:
                        self.inicio_por_num[(ident, indice)] = int(inicio.get(f"{W}val", "1"))
        if "word/styles.xml" in nomes:
            raiz = ET.fromstring(pacote.read("word/styles.xml"))
            for estilo in raiz.findall(f"{W}style"):
                ident = estilo.get(f"{W}styleId")
                nome = estilo.find(f"{W}name")
                if nome is not None:
                    self.estilo_nome[ident] = nome.get(f"{W}val", "")
                num_pr = estilo.find(f"{W}pPr/{W}numPr")
                if num_pr is not None:
                    num_id = num_pr.find(f"{W}numId")
                    nivel = num_pr.find(f"{W}ilvl")
                    if num_id is not None:
                        self.estilo_num[ident] = (
                            num_id.get(f"{W}val"),
                            int(nivel.get(f"{W}val", "0")) if nivel is not None else -1,
                        )

    def nivel_de_titulo(self, estilo_id: str | None) -> int:
        if not estilo_id:
            return 0
        nome = (self.estilo_nome.get(estilo_id) or estilo_id).lower()
        achado = re.search(r"(?:heading|t[ií]tulo|titulo)\s*(\d)", nome)
        if achado:
            return int(achado.group(1))
        if nome in ("title", "título", "titulo"):
            return 1
        return 0

    def rotulo(self, paragrafo: ET.Element, estilo_id: str | None) -> str:
        num_id, nivel = None, 0
        num_pr = paragrafo.find(f"{W}pPr/{W}numPr")
        if num_pr is not None:
            elemento_id = num_pr.find(f"{W}numId")
            elemento_nivel = num_pr.find(f"{W}ilvl")
            num_id = elemento_id.get(f"{W}val") if elemento_id is not None else None
            nivel = int(elemento_nivel.get(f"{W}val", "0")) if elemento_nivel is not None else 0
        elif estilo_id in self.estilo_num:
            num_id, nivel = self.estilo_num[estilo_id]
        if not num_id or num_id == "0":
            return ""
        abstrato = self.num_para_abstrato.get(num_id)
        niveis = self.niveis.get(abstrato or "", {})
        if nivel < 0:  # nível definido pelo vínculo estilo -> nível na numeração
            nivel = next((i for i, d in niveis.items() if d.get("estilo") == estilo_id), 0)
        definicao = niveis.get(nivel)
        if definicao is None:
            return ""
        if definicao["fmt"] in ("bullet", "none"):
            return "•" if definicao["fmt"] == "bullet" else ""
        contadores = self.contadores.setdefault(abstrato, [None] * 9)
        inicio = self.inicio_por_num.get((num_id, nivel), definicao["inicio"])
        contadores[nivel] = inicio if contadores[nivel] is None else contadores[nivel] + 1
        for mais_fundo in range(nivel + 1, 9):
            contadores[mais_fundo] = None

        def substituir(achado: re.Match) -> str:
            indice = int(achado.group(1)) - 1
            valor = contadores[indice]
            if valor is None:
                valor = niveis.get(indice, {}).get("inicio", 1)
                contadores[indice] = valor
            return _formatar_contador(valor, niveis.get(indice, {}).get("fmt", "decimal"))

        return re.sub(r"%(\d)", substituir, definicao["texto"]).strip()


def _texto_paragrafo(paragrafo: ET.Element) -> str:
    pedacos = []
    for no in paragrafo.iter():
        if no.tag == f"{W}t":
            pedacos.append(no.text or "")
        elif no.tag == f"{W}tab":
            pedacos.append("\t")
        elif no.tag in (f"{W}br", f"{W}cr"):
            pedacos.append("\n")
        elif no.tag == f"{W}delText":
            continue
    return "".join(pedacos).strip()


def _bloco_docx(elemento: ET.Element, numeracao: NumeracaoDocx, linhas: list[str]) -> None:
    for filho in elemento:
        if filho.tag == f"{W}p":
            texto = _texto_paragrafo(filho)
            estilo = filho.find(f"{W}pPr/{W}pStyle")
            estilo_id = estilo.get(f"{W}val") if estilo is not None else None
            rotulo = numeracao.rotulo(filho, estilo_id) if texto else ""
            if not texto:
                continue
            nivel = numeracao.nivel_de_titulo(estilo_id)
            corpo = f"{rotulo} {texto}".strip()
            linhas.append(f"{'#' * min(nivel + 1, 6)} {corpo}" if nivel else corpo)
        elif filho.tag == f"{W}tbl":
            linhas.append("")
            for linha in filho.findall(f"{W}tr"):
                celulas = []
                for celula in linha.findall(f"{W}tc"):
                    interno: list[str] = []
                    _bloco_docx(celula, numeracao, interno)
                    celulas.append(" / ".join(p.strip() for p in interno if p.strip()))
                linhas.append("| " + " | ".join(celulas) + " |")
            linhas.append("")
        elif filho.tag in (f"{W}sdt", f"{W}sdtContent", f"{W}ins", f"{W}smartTag", f"{W}customXml"):
            _bloco_docx(filho, numeracao, linhas)


def _copiar_midias(pacote: zipfile.ZipFile, prefixo: str, pasta: Path) -> list[dict]:
    copiadas = []
    for nome in sorted(pacote.namelist()):
        if not nome.startswith(prefixo):
            continue
        extensao = Path(nome).suffix.lower()
        if extensao not in EXT_IMAGEM:
            continue
        dados = pacote.read(nome)
        if len(dados) < 15_000:  # ícones e logotipos pequenos
            continue
        pasta.mkdir(parents=True, exist_ok=True)
        destino = pasta / f"img-{Path(nome).name}"
        destino.write_bytes(dados)
        copiadas.append({"pagina": f"imagem embutida {Path(nome).name}", "imagem": str(destino)})
    return copiadas


def extrair_docx(caminho: Path, pasta_paginas: Path) -> dict:
    resultado = {"texto": "", "unidades": 0, "leitura_visual": [], "ocr_local": [], "observacoes": []}
    with zipfile.ZipFile(caminho) as pacote:
        numeracao = NumeracaoDocx(pacote)
        raiz = ET.fromstring(pacote.read("word/document.xml"))
        corpo = raiz.find(f"{W}body")
        linhas: list[str] = []
        if corpo is not None:
            _bloco_docx(corpo, numeracao, linhas)
        for parte, titulo in (("word/footnotes.xml", "Notas de rodapé"), ("word/endnotes.xml", "Notas de fim")):
            if parte in pacote.namelist():
                notas: list[str] = []
                _bloco_docx_generico(ET.fromstring(pacote.read(parte)), notas)
                if notas:
                    linhas += ["", f"## {titulo}"] + notas
        resultado["leitura_visual"] = _copiar_midias(pacote, "word/media/", pasta_paginas)
    resultado["texto"] = "\n".join(linhas)
    resultado["unidades"] = len([l for l in linhas if l.strip()])
    if resultado["leitura_visual"]:
        resultado["observacoes"].append(
            "O documento tem imagens embutidas: verifique se contêm conteúdo relevante (diagramas, tabelas coladas)."
        )
    return resultado


def _bloco_docx_generico(raiz: ET.Element, linhas: list[str]) -> None:
    for paragrafo in raiz.iter(f"{W}p"):
        texto = _texto_paragrafo(paragrafo)
        if texto:
            linhas.append(texto)


# ----------------------------------------------------------------------------- PPTX

def extrair_pptx(caminho: Path, pasta_paginas: Path) -> dict:
    resultado = {"texto": "", "unidades": 0, "leitura_visual": [], "ocr_local": [], "observacoes": []}

    def numero(nome: str) -> int:
        achado = re.search(r"(\d+)\.xml$", nome)
        return int(achado.group(1)) if achado else 0

    with zipfile.ZipFile(caminho) as pacote:
        slides = sorted(
            (n for n in pacote.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)), key=numero
        )
        partes = []
        for nome in slides:
            n = numero(nome)
            raiz = ET.fromstring(pacote.read(nome))
            linhas = []
            for paragrafo in raiz.iter(f"{A}p"):
                texto = "".join(t.text or "" for t in paragrafo.iter(f"{A}t")).strip()
                if texto:
                    linhas.append(texto)
            nota = f"ppt/notesSlides/notesSlide{n}.xml"
            if nota in pacote.namelist():
                raiz_nota = ET.fromstring(pacote.read(nota))
                notas = [
                    "".join(t.text or "" for t in p.iter(f"{A}t")).strip() for p in raiz_nota.iter(f"{A}p")
                ]
                notas = [x for x in notas if x and not x.isdigit()]
                if notas:
                    linhas += ["(notas do apresentador)"] + notas
            partes.append(f"[[slide {n}]]\n" + "\n".join(linhas) + "\n")
        resultado["leitura_visual"] = _copiar_midias(pacote, "ppt/media/", pasta_paginas)
    resultado["texto"] = "\n".join(partes)
    resultado["unidades"] = len(slides)
    if resultado["leitura_visual"]:
        resultado["observacoes"].append(
            "A apresentação tem imagens embutidas: verifique se contêm conteúdo relevante (diagramas, capturas de tela)."
        )
    return resultado


# ----------------------------------------------------------------------------- XLSX

def extrair_xlsx(caminho: Path, max_linhas: int) -> dict:
    resultado = {"texto": "", "unidades": 0, "leitura_visual": [], "ocr_local": [], "observacoes": []}
    try:
        import openpyxl
        from openpyxl.utils import get_column_letter
    except ImportError:
        resultado["observacoes"].append(
            "openpyxl não instalado: a planilha não foi extraída. Instale com 'pip install openpyxl' ou leia o arquivo diretamente."
        )
        return resultado
    valores = openpyxl.load_workbook(str(caminho), data_only=True)
    formulas = openpyxl.load_workbook(str(caminho), data_only=False)
    partes = []
    for aba in valores.worksheets:
        aba_formulas = formulas[aba.title]
        estado = "" if aba.sheet_state == "visible" else " — ABA OCULTA"
        linhas = [f"[[aba: {aba.title}{estado}]]"]
        if estado:
            resultado["observacoes"].append(f"A aba '{aba.title}' está oculta na planilha.")
        escritas = 0
        for linha in aba.iter_rows():
            celulas = []
            for celula in linha:
                valor = celula.value
                bruto = aba_formulas.cell(row=celula.row, column=celula.column).value
                eh_formula = isinstance(bruto, str) and bruto.startswith("=")
                if valor is None and not eh_formula:
                    continue
                texto = "" if valor is None else str(valor).strip()
                if isinstance(valor, float) and valor.is_integer():
                    texto = str(int(valor))
                if eh_formula:
                    texto = f"{texto} ({bruto})" if texto else f"({bruto})"
                if texto:
                    celulas.append(f"{get_column_letter(celula.column)}: {texto}")
            if celulas:
                linhas.append(f"[L{linha[0].row}] " + " | ".join(celulas))
                escritas += 1
                if escritas >= max_linhas:
                    linhas.append(f"(extração interrompida após {max_linhas} linhas preenchidas)")
                    resultado["observacoes"].append(
                        f"A aba '{aba.title}' foi truncada em {max_linhas} linhas preenchidas."
                    )
                    break
        if len(linhas) == 1:
            linhas.append("(aba vazia)")
        partes.append("\n".join(linhas) + "\n")
    resultado["texto"] = "\n".join(partes)
    resultado["unidades"] = len(valores.worksheets)
    return resultado


# ----------------------------------------------------------------------------- HTML

class _TextoHtml(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.pedacos: list[str] = []
        self._ignorar = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._ignorar += 1
        elif tag in ("p", "br", "div", "tr", "li", "h1", "h2", "h3", "h4", "table"):
            self.pedacos.append("\n")
        elif tag in ("td", "th"):
            self.pedacos.append(" | ")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._ignorar:
            self._ignorar -= 1

    def handle_data(self, data):
        if not self._ignorar:
            self.pedacos.append(data)


# ----------------------------------------------------------------------------- Orquestração

def reunir_arquivos(entradas: list[str], pasta_zip: Path, avisos: list[str]) -> list[Path]:
    arquivos: list[Path] = []

    def adicionar(caminho: Path) -> None:
        if caminho.is_dir():
            for filho in sorted(caminho.rglob("*")):
                if filho.is_file() and not filho.name.startswith(("~$", ".")):
                    adicionar(filho)
            return
        if not caminho.is_file():
            avisos.append(f"Não encontrado: {caminho}")
            return
        if caminho.suffix.lower() == ".zip":
            destino = pasta_zip / slug(caminho.stem)
            destino.mkdir(parents=True, exist_ok=True)
            base = destino.resolve()
            with zipfile.ZipFile(caminho) as pacote:
                for membro in pacote.infolist():
                    alvo = (destino / membro.filename).resolve()
                    if not str(alvo).startswith(str(base)):
                        avisos.append(f"Entrada ignorada no ZIP (caminho inválido): {membro.filename}")
                        continue
                    pacote.extract(membro, destino)
            adicionar(destino)
            return
        arquivos.append(caminho)

    for entrada in entradas:
        adicionar(Path(entrada))
    return arquivos


def main() -> int:
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except Exception:
            pass
    analisador = argparse.ArgumentParser(description="Extrai o texto dos documentos de uma RFP.")
    analisador.add_argument("entradas", nargs="+", help="Arquivos ou pastas com os documentos da RFP")
    analisador.add_argument("--saida", required=True, help="Pasta de trabalho onde gravar a extração")
    analisador.add_argument("--dpi", type=int, default=130, help="Resolução das páginas renderizadas")
    analisador.add_argument("--max-linhas", type=int, default=5000, help="Limite de linhas por aba de planilha")
    args = analisador.parse_args()

    saida = Path(args.saida).resolve()
    pasta_extracao = saida / "extracao"
    pasta_paginas = saida / "paginas"
    pasta_extracao.mkdir(parents=True, exist_ok=True)

    avisos: list[str] = []
    arquivos = reunir_arquivos(args.entradas, saida / "zip", avisos)
    if not arquivos:
        print("Nenhum documento encontrado nas entradas informadas.")
        return 1

    inventario = []
    for indice, caminho in enumerate(arquivos, start=1):
        ident = f"D{indice}"
        extensao = caminho.suffix.lower()
        paginas_doc = pasta_paginas / ident
        registro = {"texto": "", "unidades": 0, "leitura_visual": [], "ocr_local": [], "observacoes": []}
        tipo = extensao.lstrip(".") or "sem extensão"
        try:
            if extensao == ".pdf":
                registro = extrair_pdf(caminho, paginas_doc, args.dpi)
            elif extensao == ".docx":
                registro = extrair_docx(caminho, paginas_doc)
            elif extensao in (".xlsx", ".xlsm"):
                registro = extrair_xlsx(caminho, args.max_linhas)
            elif extensao == ".pptx":
                registro = extrair_pptx(caminho, paginas_doc)
            elif extensao in EXT_TEXTO:
                registro["texto"] = ler_texto_simples(caminho)
                registro["unidades"] = registro["texto"].count("\n") + 1
            elif extensao in (".html", ".htm"):
                leitor = _TextoHtml()
                leitor.feed(ler_texto_simples(caminho))
                registro["texto"] = re.sub(r"\n\s*\n+", "\n\n", "".join(leitor.pedacos)).strip()
                registro["unidades"] = 1
            elif extensao in EXT_IMAGEM:
                paginas_doc.mkdir(parents=True, exist_ok=True)
                copia = paginas_doc / caminho.name
                shutil.copyfile(caminho, copia)
                registro["leitura_visual"] = [{"pagina": 1, "imagem": str(copia)}]
                registro["texto"] = f"[[imagem — SEM TEXTO EXTRAÍVEL: ler {copia.name}]]\n"
                registro["unidades"] = 1
            elif extensao in EXT_SEM_SUPORTE:
                registro["observacoes"].append(
                    f"Formato {extensao} não suportado pela extração. Leia o arquivo diretamente ou peça ao usuário a conversão para PDF, DOCX ou XLSX."
                )
            else:
                registro["observacoes"].append(f"Formato {extensao or 'desconhecido'} não reconhecido: não extraído.")
        except Exception as erro:  # um arquivo corrompido não deve interromper os demais
            registro["observacoes"].append(f"Falha na extração: {type(erro).__name__}: {erro}")

        destino = pasta_extracao / f"{ident}__{slug(caminho.stem)}.md"
        cabecalho = f"# {ident}: {caminho.name}\n\n"
        corpo = registro["texto"].rstrip() or "(sem texto extraído)"
        destino.write_text(cabecalho + corpo + "\n", encoding="utf-8")
        inventario.append({
            "id": ident,
            "arquivo": caminho.name,
            "caminho": str(caminho.resolve()),
            "tipo": tipo,
            "unidades": registro["unidades"],
            "caracteres": len(registro["texto"]),
            "extracao": str(destino),
            "leitura_visual": registro["leitura_visual"],
            "ocr_local": registro["ocr_local"],
            "observacoes": registro["observacoes"],
        })

    (saida / "inventario.json").write_text(
        json.dumps({"documentos": inventario, "avisos": avisos}, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(f"Documentos extraídos: {len(inventario)}  (pasta: {pasta_extracao})\n")
    for item in inventario:
        print(f"{item['id']}  {item['arquivo']}  [{item['tipo']}; {item['unidades']} unid.; {item['caracteres']} caracteres]")
        print(f"     texto: {item['extracao']}")
        if item["leitura_visual"]:
            print(f"     LEITURA VISUAL NECESSÁRIA em {len(item['leitura_visual'])} item(ns):")
            for visual in item["leitura_visual"]:
                print(f"       - {visual['pagina']}: {visual['imagem'] or 'abrir a página no arquivo original'}")
        if item["ocr_local"]:
            print(f"     OCR local aplicado nas páginas: {item['ocr_local']} (conferir com as imagens)")
        for observacao in item["observacoes"]:
            print(f"     ATENÇÃO: {observacao}")
    for aviso in avisos:
        print(f"AVISO: {aviso}")
    print(f"\nInventário: {saida / 'inventario.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
