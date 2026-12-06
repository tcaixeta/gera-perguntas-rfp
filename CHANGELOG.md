# Changelog

Todas as mudanças relevantes deste projeto são registradas aqui.
O formato segue o [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e a numeração segue o [SemVer](https://semver.org/lang/pt-BR/).

## [Unreleased]

## [0.1.0] - 2026-12-05 — Primeira versão da skill

### Adicionado
- Skill `gera-perguntas-rfp` para o Claude: `SKILL.md`, lentes de análise, checklists (geral, tecnologia e cibersegurança) e regras de redação e classificação.
- Script `extrair_documentos.py`: extração local de PDF, DOCX, XLSX, PPTX, TXT, CSV, HTML, imagens e ZIP, com aviso de abas ocultas e de páginas que exigem leitura visual.
- Script `gerar_excel.py`: validação dos campos, conferência das citações, corte pelo limite de perguntas da RFP e geração dos arquivos interno e de envio ao Cliente.
- Regra de redação de um questionamento por linha, em forma de pergunta, com o contexto repetido.
- Versão portável em arquivo único (`portavel/SKILL.md`) para outros LLMs.
- Pacote `.skill` para o aplicativo Claude.
- RFP fictícia de teste, gabarito e ferramentas de avaliação e manutenção.

### Limitações conhecidas
- Os scripts ainda não têm testes automatizados.
- A verificação de caminho na extração de ZIP compara prefixo de texto.
