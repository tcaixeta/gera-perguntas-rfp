#!/usr/bin/env python3
"""Instala (ou atualiza) a skill na pasta global do Claude: ~/.claude/skills/gera-perguntas-rfp/.

Uso:  python ferramentas/instalar_skill.py [--destino <pasta>]

Copia SKILL.md, references/ e scripts/. Os casos de teste (evals/) ficam só no projeto.
A instalação sincroniza arquivo a arquivo (copia os atuais e apaga os que saíram da skill), sem
remover a pasta, porque o aplicativo do Claude pode estar com ela aberta.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

NOME = "gera-perguntas-rfp"
PASTAS_IGNORADAS = {"evals", "__pycache__"}


def arquivos_da_skill(origem: Path) -> list[Path]:
    return sorted(
        p.relative_to(origem) for p in origem.rglob("*")
        if p.is_file() and not (set(p.relative_to(origem).parts) & PASTAS_IGNORADAS) and p.suffix != ".pyc"
    )


def main() -> int:
    origem = Path(__file__).resolve().parent.parent / "skill" / NOME
    analisador = argparse.ArgumentParser(description="Instala a skill na pasta global do Claude.")
    analisador.add_argument("--destino", default=str(Path.home() / ".claude" / "skills" / NOME))
    args = analisador.parse_args()
    destino = Path(args.destino)
    if destino.name != NOME:
        print(f"ERRO: a pasta de destino precisa se chamar '{NOME}' (recebido: {destino}).")
        return 2
    if not (origem / "SKILL.md").is_file():
        print(f"ERRO: skill não encontrada em {origem}.")
        return 2

    relativos = arquivos_da_skill(origem)
    for relativo in relativos:
        alvo = destino / relativo
        alvo.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origem / relativo, alvo)
    atuais = set(relativos)
    for antigo in sorted(p for p in destino.rglob("*") if p.is_file()):
        if antigo.relative_to(destino) not in atuais:
            antigo.unlink()

    faltando = [r for r in relativos if (destino / r).read_bytes() != (origem / r).read_bytes()]
    if faltando:
        print(f"ERRO: {len(faltando)} arquivo(s) não conferem após a cópia: {[f.as_posix() for f in faltando]}")
        return 1
    print(f"Skill instalada em {destino}")
    for relativo in relativos:
        print(f"  {relativo.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
