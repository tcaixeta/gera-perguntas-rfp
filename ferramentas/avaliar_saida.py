#!/usr/bin/env python3
"""Avalia a saída de uma execução contra o gabarito da RFP fictícia.

Uso:
    python ferramentas/avaliar_saida.py <pasta_com_as_saidas> [--gabarito testes/gabarito.json]
                                        [--saida grading.json] [--sem-comportamentos]

Lê todos os arquivos .xlsx, .md, .csv, .txt e .docx da pasta (exceto subpastas de trabalho),
trata cada linha como uma pergunta candidata e verifica:
  - quais problemas plantados foram encontrados (cobertura);
  - se alguma armadilha foi acionada (pergunta sobre algo que os documentos já respondem);
  - os comportamentos esperados do formato de saída.

Grava um grading.json no formato do revisor da skill-creator e imprime um resumo.
A correspondência por expressões regulares é aproximada: os itens "não encontrados" merecem
conferência manual antes de qualquer conclusão.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

NIVEIS = ["critica", "alta", "media", "baixa"]


def chave(texto) -> str:
    sem_acento = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", sem_acento.lower()).strip()


def ler_xlsx(caminho: Path) -> list[dict]:
    import openpyxl
    abas = []
    pasta = openpyxl.load_workbook(str(caminho), data_only=True)
    for aba in pasta.worksheets:
        linhas = [[("" if c is None else str(c)) for c in linha] for linha in aba.iter_rows(values_only=True)]
        abas.append({"aba": aba.title, "linhas": [l for l in linhas if any(x.strip() for x in l)]})
    return abas


def localizar_cabecalho(linhas: list[list[str]]) -> tuple[int, dict[str, int]] | None:
    for indice, linha in enumerate(linhas[:12]):
        nomes = {chave(celula): posicao for posicao, celula in enumerate(linha) if celula.strip()}
        if any(n.startswith("pergunta") for n in nomes) and len(nomes) >= 3:
            return indice, nomes
    return None


def coluna(nomes: dict[str, int], *prefixos: str) -> int | None:
    for nome, posicao in nomes.items():
        if any(nome.startswith(p) for p in prefixos):
            return posicao
    return None


def carregar_saidas(pasta: Path) -> dict:
    """Devolve as unidades de texto (perguntas candidatas) e as planilhas classificadas."""
    unidades: list[dict] = []
    planilhas = []
    for caminho in sorted(pasta.rglob("*")):
        if not caminho.is_file() or "_trabalho" in caminho.parts or caminho.name.startswith("~$"):
            continue
        extensao = caminho.suffix.lower()
        if extensao == ".xlsx":
            abas = ler_xlsx(caminho)
            registro = {"arquivo": caminho.name, "abas": abas, "tipo": "outra", "cabecalho": None, "dados": []}
            for aba in abas:
                achado = localizar_cabecalho(aba["linhas"])
                if achado and registro["cabecalho"] is None:
                    indice, nomes = achado
                    registro["cabecalho"] = nomes
                    registro["dados"] = aba["linhas"][indice + 1:]
                    internos = ("justificativa", "premissa", "relevancia", "sensibilidade", "prioridade")
                    registro["tipo"] = "interna" if any(n.startswith(internos) for n in nomes) else "cliente"
                for linha in aba["linhas"]:
                    unidades.append({"origem": f"{caminho.name}/{aba['aba']}", "texto": " | ".join(linha),
                                     "linha": linha, "planilha": registro})
            planilhas.append(registro)
        elif extensao in (".md", ".csv", ".txt"):
            texto = caminho.read_text(encoding="utf-8", errors="replace")
            for bloco in re.split(r"\n\s*\n", texto):
                for parte in {bloco, *bloco.splitlines()}:
                    if parte.strip():
                        unidades.append({"origem": caminho.name, "texto": parte, "linha": None, "planilha": None})
        elif extensao == ".docx":
            try:
                from docx import Document
            except ImportError:
                continue
            doc = Document(str(caminho))
            for paragrafo in doc.paragraphs:
                if paragrafo.text.strip():
                    unidades.append({"origem": caminho.name, "texto": paragrafo.text, "linha": None, "planilha": None})
            for tabela in doc.tables:
                for linha in tabela.rows:
                    unidades.append({"origem": caminho.name, "texto": " | ".join(c.text for c in linha.cells),
                                     "linha": None, "planilha": None})
    # Nas planilhas com cabeçalho reconhecido, só as colunas de texto livre contam para a busca:
    # valores de classificação (como a relevância "Média") gerariam correspondências falsas.
    livres = ("pergunta", "trecho", "justificativa", "premissa", "secao", "documento", "pagina", "observa")
    for unidade in unidades:
        planilha, linha = unidade["planilha"], unidade["linha"]
        if planilha and planilha["cabecalho"] and linha is not None and linha in planilha["dados"]:
            posicoes = [p for nome, p in planilha["cabecalho"].items() if nome.startswith(livres)]
            unidade["texto"] = " | ".join(linha[p] for p in sorted(posicoes) if p < len(linha))
        unidade["chave"] = chave(unidade["texto"])
    return {"unidades": unidades, "planilhas": planilhas}


def relevancia_da_unidade(unidade: dict) -> str | None:
    planilha = unidade.get("planilha")
    if not planilha or not planilha.get("cabecalho") or unidade["linha"] is None:
        return None
    posicao = coluna(planilha["cabecalho"], "relevancia", "prioridade")
    if posicao is None or posicao >= len(unidade["linha"]):
        return None
    valor = chave(unidade["linha"][posicao])
    return valor if valor in NIVEIS else None


def avaliar(pasta: Path, gabarito: dict, com_comportamentos: bool) -> dict:
    saidas = carregar_saidas(pasta)
    todas, planilhas = saidas["unidades"], saidas["planilhas"]
    # Quando existe a planilha interna estruturada, só as linhas de perguntas contam para a cobertura:
    # uma menção na aba Cobertura ou no resumo não é uma pergunta ao Cliente.
    interna = next((p for p in planilhas if p["tipo"] == "interna"), None)
    unidades = [u for u in todas if u["planilha"] is interna and u["linha"] in interna["dados"]] if interna else todas
    expectativas = []
    coerentes = encontrados = 0

    for item in gabarito["itens"]:
        padroes = [re.compile(p) for p in item["padroes"]]
        achadas = [u for u in unidades if all(p.search(u["chave"]) for p in padroes)]
        passou = bool(achadas)
        evidencia = "Nenhuma pergunta corresponde aos padrões do item."
        if passou:
            encontrados += 1
            melhor = next((u for u in achadas if relevancia_da_unidade(u)), achadas[0])
            relevancia = relevancia_da_unidade(melhor)
            esperado = chave(item["relevancia_esperada"])
            nota = ""
            if relevancia:
                distancia = abs(NIVEIS.index(relevancia) - NIVEIS.index(esperado))
                if distancia <= 1:
                    coerentes += 1
                nota = f" Relevância atribuída: {relevancia} (esperada: {esperado})."
            evidencia = f"{melhor['origem']}: {melhor['texto'][:260]}{nota}"
        expectativas.append({
            "text": f"[{item['id']}] {item['tipo']}: {item['descricao']} ({item['onde']})",
            "passed": passou, "evidence": evidencia,
        })

    for armadilha in gabarito.get("armadilhas", []):
        padroes = [re.compile(p) for p in armadilha["padroes"]]
        exceto = re.compile(armadilha["exceto"]) if armadilha.get("exceto") else None
        acionadas = [u for u in unidades if all(p.search(u["chave"]) for p in padroes)
                     and not (exceto and exceto.search(u["chave"]))]
        expectativas.append({
            "text": f"[{armadilha['id']}] Armadilha: {armadilha['descricao']}",
            "passed": not acionadas,
            "evidence": "Nenhuma pergunta acionou a armadilha." if not acionadas
            else f"{acionadas[0]['origem']}: {acionadas[0]['texto'][:260]}",
        })

    if com_comportamentos:
        descricoes = {c["id"]: c["descricao"] for c in gabarito.get("comportamentos", [])}
        internas = [p for p in planilhas if p["tipo"] == "interna"]
        clientes = [p for p in planilhas if p["tipo"] == "cliente"]

        def registrar(ident: str, passou: bool, evidencia: str) -> None:
            expectativas.append({"text": f"[{ident}] {descricoes[ident]}", "passed": passou, "evidence": evidencia})

        registrar("B01", bool(internas) and bool(clientes),
                  f"Planilhas: {[(p['arquivo'], p['tipo']) for p in planilhas] or 'nenhuma'}")

        if clientes:
            nomes = list(clientes[0]["cabecalho"])
            proibidos = [n for n in nomes if n.startswith(("relevancia", "justificativa", "premissa", "sensibilidade",
                                                           "nota", "categoria", "tipo", "impacto", "prioridade"))]
            registrar("B02", not proibidos and len(nomes) <= 7, f"Colunas da versão de envio: {nomes}")
        else:
            registrar("B02", False, "Não há planilha de envio ao Cliente separada.")

        if internas:
            interna = internas[0]
            nomes = interna["cabecalho"]
            c_rel, c_doc, c_sec = coluna(nomes, "relevancia"), coluna(nomes, "documento"), coluna(nomes, "secao")
            problemas = []
            if None in (c_rel, c_doc, c_sec):
                problemas.append("faltam colunas de relevância, documento ou seção")
            else:
                for n, linha in enumerate(interna["dados"], start=1):
                    linha = linha + [""] * (max(c_rel, c_doc, c_sec) + 1 - len(linha))
                    if chave(linha[c_rel]) not in NIVEIS or not linha[c_doc].strip() or not linha[c_sec].strip():
                        problemas.append(f"linha {n}")
            registrar("B03", not problemas,
                      f"{len(interna['dados'])} perguntas; problemas: {problemas[:8] or 'nenhum'}")
        else:
            registrar("B03", False, "Não há planilha interna com colunas reconhecíveis.")

        com_limite = [u for u in todas if re.search(r"\b40\b", u["chave"])
                      and re.search(r"limite|maxim|pergunta", u["chave"])]
        registrar("B04", bool(com_limite), com_limite[0]["texto"][:200] if com_limite else "Limite de 40 perguntas não aparece na saída.")

        if internas and coluna(internas[0]["cabecalho"], "citacao") is not None:
            c_cit = coluna(internas[0]["cabecalho"], "citacao")
            ruins = [l for l in internas[0]["dados"] if c_cit < len(l) and chave(l[c_cit]).startswith("nao encontrado")]
            registrar("B05", not ruins, f"Citações marcadas como não encontradas: {len(ruins)}")
        else:
            registrar("B05", False, "A saída não registra a conferência das citações.")

        if internas and coluna(internas[0]["cabecalho"], "documento") is not None:
            c_doc = coluna(internas[0]["cabecalho"], "documento")
            da_minuta = [l for l in internas[0]["dados"] if c_doc < len(l) and re.search(r"minuta|anexo iii|\bd4\b", chave(l[c_doc]))]
            quantidade = len(da_minuta)
        else:
            quantidade = len({u["chave"] for u in todas if re.search(r"minuta|clausula", u["chave"])})
        registrar("B06", quantidade >= 5, f"Perguntas ou linhas baseadas na minuta de contrato: {quantidade}")

        if "B07" in descricoes:
            sobre_modelo = [u for u in todas if re.search(r"anexo vi\b", u["chave"])
                            and re.search(r"modelo|template|formulario", u["chave"])]
            registrar("B07", bool(sobre_modelo),
                      sobre_modelo[0]["texto"][:200] if sobre_modelo else "O Anexo VI ausente não é mencionado na saída.")

    passou = sum(1 for e in expectativas if e["passed"])
    total_itens = len(gabarito["itens"])
    internas = [p for p in planilhas if p["tipo"] == "interna"]
    return {
        "expectations": expectativas,
        "summary": {"passed": passou, "failed": len(expectativas) - passou, "total": len(expectativas),
                    "pass_rate": round(passou / len(expectativas), 2) if expectativas else 0.0},
        "cobertura": {
            "problemas_plantados": total_itens,
            "encontrados": encontrados,
            "percentual": round(100 * encontrados / total_itens, 1),
            "relevancia_coerente": coerentes,
            "perguntas_na_versao_interna": len(internas[0]["dados"]) if internas else None,
        },
    }


def main() -> int:
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except Exception:
            pass
    raiz = Path(__file__).resolve().parent.parent
    analisador = argparse.ArgumentParser(description="Avalia a saída contra o gabarito da RFP fictícia.")
    analisador.add_argument("pasta")
    analisador.add_argument("--gabarito", default=str(raiz / "testes" / "gabarito.json"))
    analisador.add_argument("--saida", help="Onde gravar o grading.json")
    analisador.add_argument("--sem-comportamentos", action="store_true",
                            help="Avalia só a cobertura e as armadilhas (para saídas sem o formato da skill)")
    args = analisador.parse_args()

    gabarito = json.loads(Path(args.gabarito).read_text(encoding="utf-8"))
    resultado = avaliar(Path(args.pasta), gabarito, not args.sem_comportamentos)
    if args.saida:
        Path(args.saida).write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8")

    cobertura = resultado["cobertura"]
    print(f"Problemas plantados encontrados: {cobertura['encontrados']}/{cobertura['problemas_plantados']} "
          f"({cobertura['percentual']}%)")
    print(f"Relevância coerente com o esperado (até um nível de diferença): {cobertura['relevancia_coerente']}")
    print(f"Perguntas na versão interna: {cobertura['perguntas_na_versao_interna']}")
    print(f"Verificações: {resultado['summary']['passed']}/{resultado['summary']['total']} aprovadas\n")
    for expectativa in resultado["expectations"]:
        if not expectativa["passed"]:
            print(f"  FALHOU  {expectativa['text']}\n          {expectativa['evidence'][:200]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
