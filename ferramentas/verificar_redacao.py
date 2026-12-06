#!/usr/bin/env python3
"""Verifica a regra "um questionamento por linha" em um caderno de perguntas gerado.

Uso:  python ferramentas/verificar_redacao.py <pasta-ou-arquivo .xlsx> [--listar]

Lê a coluna "Pergunta" (da versão interna, se houver; senão, da versão de envio) e aponta:
  - alíneas "(a)", "(b)" ou marcadores dentro da pergunta;
  - mais de um ponto de interrogação;
  - pergunta que não termina com ponto de interrogação;
  - pedidos encadeados no trecho do pedido: "; e", "indicando", "informando também", "bem como",
    "além de", ou um segundo verbo de pedido ("e esclarecer", "e informar", "e confirmar"...).

A separação entre contexto e pedido é feita no último verbo de abertura ("Poderiam", "Está correto",
"Solicita-se", "Qual"...). É uma heurística: os casos apontados merecem leitura, não são prova de erro.
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path

ABERTURAS = r"(poderiam|poderia|esta correto|estao corretos|solicita-se|solicitamos|qual |quais |ha |existe |e correto|pode-se|a rhva|o cliente)"
VERBOS = r"(esclarecer|informar|indicar|confirmar|fornecer|detalhar|disponibilizar|apresentar|especificar|definir|abrir)"
ENCADEADORES = [
    (r";\s+e\b", "'; e' no pedido"),
    (r"\bindicando\b", "'indicando'"),
    (r"\binformando\b", "'informando'"),
    (r"\bbem como\b", "'bem como'"),
    (r"\balem de\b", "'além de'"),
    (rf"\be\s+(se\s+)?{VERBOS}\b", "segundo verbo de pedido ('e esclarecer', 'e informar'...)"),
    (rf",\s+{VERBOS}\b", "segundo verbo de pedido após vírgula"),
    (r"\be,\s+em caso (afirmativo|positivo|negativo)", "'e, em caso afirmativo' (pergunta condicional encadeada)"),
]


def sem_acento(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()


def parte_do_pedido(pergunta: str) -> str:
    """Devolve o trecho a partir da última abertura de pedido (o que vem antes é contexto)."""
    plano = sem_acento(pergunta)
    posicoes = [m.start() for m in re.finditer(rf"(?:(?<=[.!?;:]\s)|^){ABERTURAS}", plano)]
    return plano[posicoes[-1]:] if posicoes else plano


def problemas_da_pergunta(pergunta: str) -> list[str]:
    achados = []
    texto = pergunta.strip()
    if re.search(r"\([a-e]\)|\b[a-e]\)\s|\(i{1,3}\)|^\s*[-•]", texto, flags=re.M):
        achados.append("alíneas ou marcadores")
    if texto.count("?") > 1:
        achados.append("mais de um '?'")
    if not texto.endswith("?"):
        achados.append("não termina com '?'")
    pedido = parte_do_pedido(texto)
    for padrao, nome in ENCADEADORES:
        if re.search(padrao, pedido):
            achados.append(f"encadeamento: {nome}")
    return achados


def ler_perguntas(caminho: Path) -> tuple[str, list[tuple[str, str]]]:
    import openpyxl
    arquivos = [caminho] if caminho.is_file() else sorted(
        p for p in caminho.glob("*.xlsx") if not p.name.startswith("~$"))
    arquivos.sort(key=lambda p: 0 if "INTERNO" in p.name.upper() else 1)
    for arquivo in arquivos:
        aba = openpyxl.load_workbook(str(arquivo), data_only=True).worksheets[0]
        linhas = list(aba.iter_rows(values_only=True))
        for indice, linha in enumerate(linhas[:12]):
            nomes = [sem_acento(str(c or "")) for c in linha]
            if "pergunta" in nomes:
                c_perg = nomes.index("pergunta")
                c_id = next((i for i, n in enumerate(nomes) if n in ("id", "no", "n", "numero")), 0)
                dados = [(str(l[c_id] or ""), str(l[c_perg] or "")) for l in linhas[indice + 1:] if l[c_perg]]
                return arquivo.name, dados
    return "", []


def main() -> int:
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except Exception:
            pass
    analisador = argparse.ArgumentParser(description="Verifica a regra de um questionamento por linha.")
    analisador.add_argument("caminho")
    analisador.add_argument("--listar", action="store_true", help="Mostra o texto de cada pergunta apontada")
    args = analisador.parse_args()

    arquivo, perguntas = ler_perguntas(Path(args.caminho))
    if not perguntas:
        print("Nenhuma coluna 'Pergunta' encontrada.")
        return 1
    apontadas = [(ident, texto, problemas_da_pergunta(texto)) for ident, texto in perguntas]
    apontadas = [a for a in apontadas if a[2]]
    contagem: dict[str, int] = {}
    for _, _, problemas in apontadas:
        for problema in problemas:
            contagem[problema] = contagem.get(problema, 0) + 1
    tamanhos = sorted(len(t) for _, t in perguntas)
    print(f"Arquivo: {arquivo}")
    print(f"Perguntas: {len(perguntas)}  |  sem apontamento: {len(perguntas) - len(apontadas)}  |  apontadas: {len(apontadas)}")
    print(f"Tamanho da pergunta (caracteres): mediana {tamanhos[len(tamanhos) // 2]}, máximo {tamanhos[-1]}")
    for problema, quantidade in sorted(contagem.items(), key=lambda x: -x[1]):
        print(f"  {quantidade:3d}  {problema}")
    if args.listar:
        for ident, texto, problemas in apontadas:
            print(f"\n{ident}  [{'; '.join(problemas)}]\n  {texto}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
