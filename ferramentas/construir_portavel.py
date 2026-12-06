#!/usr/bin/env python3
"""Monta a versão portável (um único SKILL.md) a partir das referências da skill.

Uso:  python ferramentas/construir_portavel.py

Junta portavel/nucleo.md (fluxo adaptado para qualquer LLM, sem scripts) com as referências
de skill/gera-perguntas-rfp/references/, para que as duas versões nunca fiquem diferentes.
Rode de novo sempre que editar uma referência ou o núcleo.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REFERENCIAS = RAIZ / "skill" / "gera-perguntas-rfp" / "references"
PARTES = [
    ("A", "lentes-de-analise.md"),
    ("B", "checklist-geral.md"),
    ("C", "checklist-tecnologia.md"),
    ("D", "checklist-ciberseguranca.md"),
    ("E", "redacao-e-classificacao.md"),
    ("F", "creditos.md"),
]
# Seções que só fazem sentido na versão com scripts.
SECOES_REMOVIDAS = {"redacao-e-classificacao.md": [r"## \d+\. Formato do `perguntas\.json`"]}


def remover_secao(texto: str, padrao_titulo: str) -> str:
    """Remove uma seção de nível 2 (do título até o próximo título de nível 2)."""
    return re.sub(rf"(?ms)^{padrao_titulo}.*?(?=^## |\Z)", "", texto)


def preparar(nome: str, letra: str) -> str:
    texto = (REFERENCIAS / nome).read_text(encoding="utf-8")
    texto = remover_secao(texto, r"## Sumário")
    for padrao in SECOES_REMOVIDAS.get(nome, []):
        texto = remover_secao(texto, padrao)
    # Renumera as seções de nível 2 depois das remoções.
    contador = 0

    def renumerar(achado: re.Match) -> str:
        nonlocal contador
        contador += 1
        return f"## {contador}. {achado.group(1)}"

    texto = re.sub(r"(?m)^## \d+\. (.+)$", renumerar, texto)
    # Rebaixa os títulos um nível e identifica a parte.
    texto = re.sub(r"(?m)^(#{1,5}) ", lambda a: "#" + a.group(1) + " ", texto)
    texto = re.sub(r"(?m)^## (.+)$", lambda a: f"## Parte {letra}: {a.group(1)}", texto, count=1)
    # Referências a arquivos viram referências às partes deste documento.
    for outra_letra, outro_nome in PARTES:
        texto = texto.replace(f"`{outro_nome}`", f"Parte {outra_letra}")
    texto = texto.replace("(ver lentes de análise, seção 4)", "(ver Parte A, seção 4)")
    return texto.strip() + "\n"


def main() -> int:
    nucleo = (RAIZ / "portavel" / "nucleo.md").read_text(encoding="utf-8").strip()
    blocos = [nucleo, "---"]
    for letra, nome in PARTES:
        blocos.append(preparar(nome, letra))
    saida = RAIZ / "portavel" / "SKILL.md"
    conteudo = "\n\n".join(blocos).rstrip() + "\n"
    saida.write_text(conteudo, encoding="utf-8")
    print(f"{saida}  ({len(conteudo.splitlines())} linhas, {len(conteudo)} caracteres)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
