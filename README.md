# gera-perguntas-rfp

**Skill para o Claude que lê todos os documentos de uma RFP e entrega, em Excel, o caderno de perguntas de esclarecimento que o Proponente deve enviar ao Cliente antes de montar a proposta.**

Para equipes de pré-vendas, arquitetura de soluções e propostas, com foco em RFPs de tecnologia e cibersegurança.

## Por que usar

- **Encontra o que falta para precificar.** Informações ausentes, ambiguidades, contradições entre documentos, requisitos não verificáveis, premissas implícitas e riscos contratuais.
- **Cada pergunta é rastreável.** Documento, seção, página e trecho literal, conferidos por script contra o texto extraído.
- **Duas versões, sem vazamento.** Um arquivo interno, com justificativa, premissa e relevância, e um arquivo de envio só com a referência e a pergunta.
- **Tudo local.** Nenhum conteúdo da RFP é enviado a serviços externos.

## Início rápido

Requer Python 3.10 ou superior e `openpyxl`. `PyMuPDF` é recomendado, para PDF e páginas escaneadas.

**1. Instale a skill no Claude Code:**

```powershell
python ferramentas/instalar_skill.py
```

**2. Em uma sessão do Claude Code, anexe os documentos da RFP e peça:**

```text
Recebemos esta RFP. Preciso levantar as dúvidas para enviar ao cliente antes de montar a proposta.
```

Ou chame `/gera-perguntas-rfp`. A skill gera `Perguntas_RFP_<Cliente>_INTERNO.xlsx` e `Perguntas_RFP_<Cliente>_ENVIO_CLIENTE.xlsx`.

**3. Para conferir a instalação sem uma RFP real, rode o extrator no pacote fictício:**

```powershell
python skill/gera-perguntas-rfp/scripts/extrair_documentos.py testes/rfp-ficticia --saida _teste
```

Saída esperada: `Documentos extraídos: 5`, com aviso de aba oculta na planilha e de duas páginas de leitura visual na minuta digitalizada.

## Como funciona

```mermaid
flowchart TD
    A[Documentos da RFP<br/>PDF, DOCX, XLSX, PPTX, ZIP] --> B[extrair_documentos.py<br/>texto, abas ocultas, páginas escaneadas]
    B --> C[Leitura integral e mapa da RFP<br/>tabela de fatos]
    C --> D[Checklists do tema<br/>geral, tecnologia, cibersegurança]
    D --> E[Cinco lentes de análise<br/>completude, texto, consistência, premissas, risco]
    E --> F[Filtro, redação e classificação<br/>um questionamento por linha]
    F --> G[gerar_excel.py<br/>valida campos e confere citações]
    G --> H[INTERNO.xlsx<br/>todas as perguntas e cobertura]
    G --> I[ENVIO_CLIENTE.xlsx<br/>só referência e pergunta]
```

## Capacidades

| Recurso | Capacidade técnica | Benefício |
|---|---|---|
| Extração local | PDF, DOCX, XLSX, PPTX, TXT, CSV, HTML, imagens e ZIP; DOCX e PPTX só com a biblioteca padrão | Funciona sem serviços externos |
| Páginas escaneadas | Renderiza a página para leitura visual e confere as citações contra a transcrição | Contrato digitalizado entra na análise |
| Conteúdo oculto | Sinaliza abas ocultas de planilhas | Evidência interna, nunca citada ao Cliente |
| Conferência de citações | Compara cada trecho citado com o documento, ignorando acentos, quebras de linha e de página | Nenhuma citação inventada chega ao Cliente |
| Classificação | Relevância, categoria, tipo de lacuna e impacto em listas fechadas | Filtros e contagens diretos no Excel |
| Limite de perguntas | Marca o que cabe no limite da RFP e permite priorizar o envio | O arquivo de envio sai pronto |
| Sensibilidade competitiva | Marca perguntas reformuladas ou retidas | Evita expor a estratégia aos concorrentes |
| Regra de redação | Um questionamento por linha, em forma de pergunta, com o contexto repetido | Respostas do Cliente fáceis de cruzar |

## Uso em outros ambientes

- **Aplicativo Claude (claude.ai):** envie [dist/gera-perguntas-rfp.skill](dist/gera-perguntas-rfp.skill) em Configurações > Skills. Os scripts dependem da execução de código do ambiente.
- **Outros LLMs:** use [portavel/SKILL.md](portavel/SKILL.md) como instrução do sistema, instrução de projeto ou arquivo de conhecimento, e anexe os documentos. Onde houver limite de tamanho para instruções, anexe o arquivo como conhecimento. Sem execução de código, a entrega sai em CSV.

## Estrutura do projeto

| Caminho | Conteúdo |
|---|---|
| [skill/gera-perguntas-rfp/](skill/gera-perguntas-rfp/) | Código-fonte da skill: `SKILL.md`, `references/` (lentes de análise e checklists) e `scripts/` (extração e geração dos Excel). |
| [skill/gera-perguntas-rfp/evals/](skill/gera-perguntas-rfp/evals/) | Casos de teste no formato lido por `claude plugin eval`. |
| [portavel/SKILL.md](portavel/SKILL.md) | Versão portável em um único arquivo, sem scripts. É gerada; não edite à mão. |
| [portavel/nucleo.md](portavel/nucleo.md) | Fluxo da versão portável. É a parte que se edita. |
| [dist/gera-perguntas-rfp.skill](dist/gera-perguntas-rfp.skill) | Pacote da skill para o aplicativo Claude. |
| [testes/rfp-ficticia/](testes/rfp-ficticia/) | Pacote de RFP fictícia (Cliente inventado) com problemas plantados. |
| [testes/gabarito.json](testes/gabarito.json) | Os 40 problemas plantados, 3 armadilhas e 7 verificações de comportamento. |
| [ferramentas/](ferramentas/) | Scripts de manutenção. |
| [skill/gera-perguntas-rfp-workspace/](skill/gera-perguntas-rfp-workspace/) | Resultados das rodadas de teste. |

<details>
<summary><b>Manutenção e testes</b></summary>

Depois de editar a skill em `skill/gera-perguntas-rfp/`, regenere a versão portável e reinstale:

```powershell
python ferramentas/construir_portavel.py
```

```powershell
python ferramentas/instalar_skill.py
```

Para regenerar o pacote de teste e avaliar uma saída contra o gabarito:

```powershell
python ferramentas/gerar_rfp_ficticia.py
```

```powershell
python ferramentas/avaliar_saida.py <pasta-com-os-arquivos-gerados>
```

O avaliador usa expressões regulares e é aproximado: confira manualmente os itens que ele apontar como não encontrados.

Para conferir a regra de um questionamento por linha em um caderno gerado:

```powershell
python ferramentas/verificar_redacao.py <pasta-com-os-arquivos-gerados> --listar
```

Dependências dos scripts: Python 3.10 ou superior, `openpyxl` (obrigatório), `PyMuPDF` (recomendado) ou `pypdf`. DOCX e PPTX usam só a biblioteca padrão.

</details>

## Créditos

Partes das lentes e dos checklists adaptam skills de código aberto. Fontes e licenças em [creditos.md](skill/gera-perguntas-rfp/references/creditos.md).
