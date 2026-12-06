# Redação, classificação e formato de saída

## Sumário

1. Como redigir a pergunta
2. Sensibilidade competitiva
3. Relevância
4. Categoria, tipo de lacuna e impacto
5. Justificativa e premissa
6. Formato do `perguntas.json`
7. Colunas dos arquivos de saída

## 1. Como redigir a pergunta

A pergunta será lida por alguém do Cliente que não participou da sua análise e que responderá dezenas de perguntas de vários proponentes. Ela precisa ser entendida sozinha e respondida em uma ou duas frases.

- **Autossuficiente:** comece situando o ponto ("O item 5.3 do Termo de Referência estabelece que..."). Quem lê não deve precisar abrir o documento para entender a dúvida.
- **Um questionamento por pergunta.** Cada linha pede uma única coisa. Não use tópicos, alíneas "(a), (b), (c)" nem pedidos encadeados por "e"; perguntas múltiplas recebem meia resposta e dificultam o cruzamento com as respostas do Cliente. Quando o mesmo trecho gera várias dúvidas, escreva uma pergunta para cada uma, repetindo a frase de contexto em todas. As perguntas desdobradas compartilham documento, seção e trecho, e cada uma tem a sua própria justificativa, premissa e relevância.
- **Nomes, não códigos.** Cite os documentos pelo nome que o Cliente usa ("Termo de Referência", "Anexo IV"), nunca pelos identificadores internos (`D2`, `NR1`).
- **Fechada sempre que possível.** Prefira confirmar uma interpretação ou oferecer alternativas a perguntar de forma aberta. "Está correto o entendimento de que as licenças do SIEM são de titularidade do Cliente e serão renovadas por ele durante toda a vigência?" recebe "sim" ou "não". "Como funcionará o licenciamento?" recebe um parágrafo vago.
- **Peça o dado, não a opinião.** "Qual é o volume médio e de pico de eventos por segundo?" em vez de "O volume de eventos é alto?".
- **Tom formal e neutro.** Terceira pessoa ou impessoal, sem adjetivos, sem crítica ao documento ("a RFP é omissa", "o texto é confuso") e sem argumentação. A pergunta esclarece; não negocia.
- **Em contradições, cite os dois lados** com seus locais e pergunte qual prevalece.
- **Em listas abertas, peça a lista ou o limite.** "Poderiam fornecer a relação completa das tecnologias abrangidas?" ou "Poderiam confirmar se o escopo se limita às tecnologias listadas?" (escolha a que obtém a resposta mais útil; se as duas importam, são duas perguntas).
- **Forma interrogativa.** Redija o pedido como pergunta direta, terminada em ponto de interrogação ("Poderiam informar...?", "Está correto o entendimento de que...?"), e não como solicitação afirmativa ("Solicita-se informar...").
- **Não proponha a resposta que favorece o Proponente** de forma que pareça indução; ofereça a interpretação mais plausível tecnicamente.

Fórmulas úteis:

- Confirmação: "Está correto o entendimento de que [interpretação]?"
- Dado ausente: "Poderiam informar [dado], com [unidade, período, detalhamento]?"
- Contradição: "O item X do [documento A] indica [valor 1], enquanto o item Y do [documento B] indica [valor 2]. Poderiam esclarecer qual prevalece?"
- Limite: "Poderiam esclarecer qual é o limite aplicável a [obrigação]?"
- Anexo ausente: "O item X faz referência ao [anexo], que não consta do pacote recebido. Poderiam disponibilizá-lo?"
- Responsabilidade: "Poderiam esclarecer a quem cabe [atividade ou custo]: ao Cliente ou à Contratada?"

**Exemplo de desdobramento.** Em vez de uma pergunta com alíneas:

> Os itens 3.3-22 e 5.1 do Anexo Técnico 3 atribuem ao FORNECEDOR a "manutenção e gestão" dos ambientes SAP GRC e NextLabs. Poderiam esclarecer a quem cabem: (a) a administração técnica; (b) a aplicação de support packages, notas e upgrades de versão; e (c) o transporte de mudanças entre ambientes.

escreva três perguntas, cada uma em sua linha, mantendo o contexto:

> Os itens 3.3-22 e 5.1 do Anexo Técnico 3 atribuem ao FORNECEDOR a "manutenção e gestão" dos ambientes SAP GRC e NextLabs. Poderiam esclarecer a quem cabe, para SAP GRC Access Control e NextLabs, a administração técnica (Basis, banco de dados, sistema operacional, monitoramento de disponibilidade e cópias de segurança)?

> Os itens 3.3-22 e 5.1 do Anexo Técnico 3 atribuem ao FORNECEDOR a "manutenção e gestão" dos ambientes SAP GRC e NextLabs. Poderiam esclarecer a quem cabe, para SAP GRC Access Control e NextLabs, a aplicação de support packages, notas e upgrades de versão?

> Os itens 3.3-22 e 5.1 do Anexo Técnico 3 atribuem ao FORNECEDOR a "manutenção e gestão" dos ambientes SAP GRC e NextLabs. Poderiam esclarecer a quem cabe, para SAP GRC Access Control e NextLabs, o transporte de mudanças entre ambientes?

**Pedidos encadeados sem alíneas também se desdobram.** O sinal é a pergunta que continua depois de já ter pedido algo: "; e", "indicando", "informando também", "bem como", "além de", um segundo "ou a confirmação de que". Teste: se o Cliente pudesse responder a primeira parte e esquecer a segunda, são duas perguntas. Em vez de:

> O item 5.1 do Anexo Técnico 3 informa a existência de 110 ambientes SAP, e o item 3.3-1 cita as versões SAP 4.0, 4.7, ECC 6.0 e S/4HANA. Poderiam abrir a relação dos 110 ambientes, com produto e versão, tipo, mandantes e empresa ou unidade atendida, indicando quais estão conectados ao SAP GRC Access Control e ao SailPoint IGA e quais são administrados manualmente; e a confirmação de que o escopo se limita a sistemas ABAP, ou a indicação de outros componentes abrangidos.

escreva:

> O item 5.1 do Anexo Técnico 3 informa a existência de 110 ambientes SAP, e o item 3.3-1 cita as versões SAP 4.0, 4.7, ECC 6.0 e S/4HANA. Poderiam abrir a relação dos 110 ambientes, com produto e versão, tipo (desenvolvimento, qualidade, produção, sandbox), mandantes e empresa ou unidade atendida?

> O item 5.1 do Anexo Técnico 3 informa a existência de 110 ambientes SAP, e o item 3.3-1 cita as versões SAP 4.0, 4.7, ECC 6.0 e S/4HANA. Poderiam indicar quais dos 110 ambientes estão conectados ao SAP GRC Access Control e ao SailPoint IGA e quais são administrados manualmente?

> O item 5.1 do Anexo Técnico 3 informa a existência de 110 ambientes SAP, e o item 3.3-1 cita as versões SAP 4.0, 4.7, ECC 6.0 e S/4HANA. Poderiam confirmar se o escopo se limita a sistemas ABAP ou indicar os outros componentes abrangidos (por exemplo, usuários de banco de dados SAP HANA, SAP Fiori e Gateway, BW, portais e soluções SAP em nuvem)?

Os atributos de um mesmo pedido (as colunas da relação: produto, versão, tipo, mandantes) ficam juntos; o que se separa são pedidos distintos. Termine cada pergunta com ponto de interrogação.

Continuam sendo um único questionamento, porque pedem uma única resposta:

- a lista de atributos de um mesmo item ("fabricante, produto e versão da plataforma");
- a alternativa fechada ("à RHVA ou à CONTRATADA?", "substituem ou complementam as licenças atuais?");
- uma interpretação a confirmar ("Está correto o entendimento de que...?"), desde que seja uma só afirmação; duas afirmações independentes são duas perguntas;
- a partição de um conjunto ("quais atividades devem ser presenciais e quais podem ser remotas?").

Viram linha própria: o seguimento condicional ("e, em caso afirmativo, qual?" passa a ser uma pergunta separada, que pode começar por "Caso [condição], poderiam informar...?") e qualquer segundo verbo de pedido ("...e esclarecer", "...e informar").

**Exemplo de redação.** Achado bruto: o termo de referência diz "monitorar todos os ativos críticos, incluindo, mas não se limitando a, servidores e firewalls", e não há inventário.

- Fraca: "Quais ativos serão monitorados?" (aberta, sem referência, não diz o que precisa vir na resposta)
- Boa: "O item 4.2 do Termo de Referência estabelece o monitoramento de 'todos os ativos críticos, incluindo, mas não se limitando a, servidores e firewalls'. Poderiam fornecer a relação dos ativos a monitorar, com a quantidade por tipo?"

## 2. Sensibilidade competitiva

Em regra, o Cliente consolida as perguntas e distribui as respostas a todos os proponentes. Uma pergunta pode entregar aos concorrentes a sua estratégia, e ao Cliente uma fraqueza sua. Antes de fechar cada pergunta, verifique se o texto revela:

- a solução, a arquitetura, o produto ou o fabricante que o Proponente pretende ofertar;
- parceiros, subcontratados ou consórcios;
- a estratégia de preço (onde pretende reduzir custo, que modelo comercial alternativo quer propor);
- uma limitação do Proponente (não ter certa certificação, não atuar em certa localidade, não atender um requisito);
- um diferencial que os concorrentes poderiam copiar;
- uma brecha da RFP que beneficia o Proponente e que seria melhor não ver corrigida para todos.

Classifique:

- **Nenhuma:** a pergunta pode ir como está.
- **Reformulada:** o tema é sensível e o texto foi escrito (ou reescrito) em termos neutros de propósito; quem transpuser a pergunta não deve acrescentar detalhes. Exemplo: em vez de "É aceita a solução do fabricante X?", perguntar "Serão aceitas soluções equivalentes às citadas no item 6.1, desde que atendam aos requisitos funcionais?". Em vez de "Podemos operar o SOC a partir de Portugal?", perguntar "Há exigência de que a operação seja realizada a partir de território nacional?".
- **Reter:** não há forma neutra de perguntar sem expor o Proponente, ou a pergunta alerta os concorrentes para uma vantagem. Ela fica só na versão interna, e o usuário decide se envia, se trata como premissa na proposta ou se pergunta por outro canal.

Sempre que marcar `Reformulada` ou `Reter`, explique na nota de sensibilidade o que foi evitado e por quê, e o que o usuário precisa decidir. Não reformule a ponto de a pergunta deixar de obter a resposta de que o Proponente precisa.

Um caso recorrente: a pergunta cuja resposta pode fechar uma opção para todos (por exemplo, perguntar se a operação pode ser remota e receber "não"). Contradições sobre elementos essenciais precisam ser esclarecidas mesmo assim; nos demais casos, registre o risco na nota e deixe a decisão com o usuário.

## 3. Relevância

A relevância mede **quanto a resposta muda a proposta** e **quão arriscado é seguir com uma premissa** se o Cliente não responder. Use a escala abaixo; em caso de dúvida entre dois níveis, pese impacto e fragilidade da premissa (ver lentes de análise, seção 4).

| Relevância | Critério | Exemplos típicos |
|---|---|---|
| **Crítica** | Sem a resposta não é possível dimensionar ou precificar uma parte central do escopo, ou a exposição a risco é ilimitada, ou há contradição sobre um elemento essencial. Nenhuma premissa é segura. | Volumetria que direciona o preço não informada; vigência contraditória; responsabilidade ilimitada; escopo central indefinido; critério de avaliação inconsistente |
| **Alta** | A resposta altera de forma significativa a solução, o esforço, o preço ou o risco. É possível adotar uma premissa, mas errar custa caro. | Titularidade de licenças; cobertura horária divergente; multa sem teto; fronteira de responsabilidade em resposta a incidentes; anexo técnico não fornecido |
| **Média** | A resposta afeta um aspecto delimitado da solução ou da proposta. Existe uma premissa razoável e o erro é absorvível. | Formato e periodicidade de relatórios; certificações específicas da equipe; detalhe de um SLA secundário |
| **Baixa** | Esclarecimento formal ou de detalhe, com impacto pequeno. | Formato de arquivo da proposta; termo vago em requisito desejável; erro de numeração |

Distribuição: não force uma curva. Se a RFP for bem escrita, haverá poucas críticas; se for ruim, muitas. Mas desconfie de um caderno em que metade das perguntas é Crítica: o nível perde o significado para quem vai priorizar.

## 4. Categoria, tipo de lacuna e impacto

Use exatamente os valores abaixo. Listas fechadas permitem filtrar e contar no Excel.

**Categoria** (o assunto da pergunta):

1. Escopo e entregáveis
2. Volumetria e dimensionamento
3. Requisitos técnicos e arquitetura
4. Segurança, privacidade e conformidade
5. Níveis de serviço e penalidades
6. Equipe, governança e operação
7. Prazos, cronograma e transição
8. Modelo comercial e precificação
9. Condições contratuais e jurídicas
10. Processo da RFP e avaliação
11. Ambiente atual e responsabilidades do Cliente

**Tipo de lacuna** (a natureza do problema):

- Informação ausente
- Anexo ou documento não fornecido (use também para documento recebido incompleto, como uma minuta com cláusulas faltando)
- Ambiguidade
- Contradição
- Requisito não verificável
- Premissa implícita
- Risco contratual ou comercial

**Impacto** (onde a resposta pesa; um ou mais): Técnico, Comercial, Contratual, Prazo.

## 5. Justificativa e premissa

Estes campos só existem na versão interna e são o que torna o caderno útil para quem vai escrever a proposta.

**Justificativa:** uma ou duas frases dizendo o que a resposta muda. Evite o genérico ("importante para o dimensionamento"). Diga o mecanismo: "O volume de eventos define a licença do SIEM e o número de analistas por turno, os dois maiores itens de custo do serviço."

**Premissa se não houver resposta:** o que o Proponente declarará na proposta. Precisa ser específica e defensável: "Será considerado volume médio de 3.000 EPS, com pico de 5.000 EPS (valor de referência, a validar pelo Proponente); volumes superiores serão objeto de repactuação." Quando o número não vem dos documentos, diga que é valor de referência. Quando nenhuma premissa for segura (típico das críticas), diga isso e indique a consequência: "Sem resposta, não é possível precificar; recomenda-se condicionar a proposta ou reavaliar a participação." Em contradições, a premissa é qual dos dois valores será adotado e por quê.

## 6. Formato do `perguntas.json`

Codificação UTF-8. A ordem das perguntas no arquivo não importa: o script ordena e numera.

```json
{
  "cliente": "Nome do Cliente",
  "cliente_sigla": "Opcional: sigla ou nome curto, usado no nome dos arquivos",
  "rfp": "Identificação e objeto resumido da RFP",
  "temas_pendentes": ["Opcional: temas a verificar quando documentos não recebidos chegarem"],
  "regras_qa": {
    "prazo": "Data e hora limite para envio das perguntas, ou vazio",
    "canal": "E-mail, portal ou outro",
    "formato": "Template ou formato exigido, ou vazio",
    "limite_perguntas": null,
    "observacoes": "Outras regras relevantes"
  },
  "documentos": [
    {
      "id": "D1",
      "arquivo": "01_Edital.pdf",
      "titulo": "Edital da RFP",
      "leitura": "Completa",
      "observacao": ""
    }
  ],
  "perguntas": [
    {
      "relevancia": "Crítica",
      "categoria": "Volumetria e dimensionamento",
      "tipo_lacuna": "Informação ausente",
      "impacto": ["Técnico", "Comercial"],
      "documento": "D2",
      "secao": "4.2",
      "pagina": "7",
      "trecho": "cópia literal do trecho do documento",
      "pergunta": "Texto final, como será enviado ao Cliente.",
      "justificativa": "O que a resposta muda na proposta.",
      "premissa": "O que será assumido se não houver resposta.",
      "sensibilidade": "Nenhuma",
      "nota_sensibilidade": "",
      "priorizar_envio": false
    }
  ]
}
```

Regras dos campos:

- `documentos[].id` segue o `inventario.json` gerado na extração (`D1`, `D2`...). Documentos citados pela RFP e não recebidos entram na lista com `NR1`, `NR2`..., leitura `Não recebido`, `titulo` preenchido e sem `arquivo`; a pergunta que pede um deles usa como `documento` o documento que o cita. `leitura` é `Completa`, `Parcial` (inclui o documento recebido incompleto), `Não lido` ou `Não recebido`; use `observacao` para explicar limitações (páginas lidas visualmente, páginas ilegíveis, onde o documento é citado). `titulo` é o nome pelo qual o Cliente chama o documento; é ele que aparece no arquivo de envio.
- `documento` é o `id` do documento principal da pergunta. Em contradições, use o primeiro documento em `documento` e `pagina`, e escreva em `secao` as duas origens, com o nome do documento entre parênteses: "2.1 (Edital) e Cl. 2ª (Minuta de Contrato)". Use nomes, não identificadores, porque `secao` vai para o arquivo de envio.
- `pagina` é texto; deixe vazio quando o formato não tiver páginas (DOCX, XLSX). Em planilhas, coloque a aba e a linha em `secao` ("Aba Preços, linha 12").
- `trecho` é cópia literal, no idioma original. Para citar partes não contíguas, separe com ` [...] `. Em contradições, separe os dois trechos com ` || ` e prefixe o segundo com o seu documento: `"vigência de 36 meses || D4: prazo de 24 (vinte e quatro) meses"`. Pode ficar vazio apenas quando a pergunta trata de algo que não aparece em lugar nenhum; nesse caso `secao` indica onde a informação seria esperada.
- Como a conferência do `trecho` funciona: ignora maiúsculas, acentos, pontuação, quebras de linha e de página. Em tabelas e planilhas, cite o conteúdo das células e separe uma célula da outra com ` [...] ` (por exemplo, `"Testes de intrusão [...] teste"`). Trechos muito curtos (um número, uma unidade) são conferidos como valor isolado e precisam estar escritos como na extração (`6200`, não `6.200`); prefira citar o suficiente para identificar a passagem. Conteúdo oculto (aba oculta, comentário) não entra no `trecho`: registre-o na justificativa. Trechos de páginas lidas visualmente são conferidos contra `_trabalho/transcricoes/<Dn>.md`.
- `limite_perguntas` é um número inteiro ou `null`.
- `priorizar_envio` é opcional e só tem efeito quando há limite de perguntas: a pergunta marcada com `true` ocupa uma vaga do arquivo de envio antes das demais, sem que a relevância precise ser alterada. Sem marcação, as vagas são preenchidas por relevância e, dentro do mesmo nível, pela ordem dos documentos e das seções. Como cada questionamento ocupa uma linha, é comum o corte cair no meio de um nível (por exemplo, cabem 29 das 36 Altas): nesse caso, a ordem dos documentos não é um bom critério, e é com `priorizar_envio` que se escolhe quais perguntas desse nível entram, pelo peso de cada uma no preço e no risco.
- `sensibilidade` é `Nenhuma`, `Reformulada` ou `Reter`. Para as duas últimas, `nota_sensibilidade` é obrigatória.

## 7. Colunas dos arquivos de saída

Use esta estrutura também quando não for possível gerar Excel e a entrega for em CSV ou tabela.

**Versão interna** (`..._INTERNO.xlsx`), aba Perguntas:

`ID` | `Relevância` | `Categoria` | `Tipo de lacuna` | `Impacto` | `Documento` | `Seção / Item` | `Página` | `Trecho citado` | `Pergunta` | `Justificativa / impacto na proposta` | `Premissa se não houver resposta` | `Sensibilidade` | `Nota de sensibilidade` | `Citação conferida` | `Dentro do limite` (só quando a RFP limita o número de perguntas)

Aba Cobertura: documentos analisados com a situação da leitura, regras de esclarecimento da RFP e contagens por relevância, categoria e tipo de lacuna.

**Versão para envio ao Cliente** (`..._ENVIO_CLIENTE.xlsx`):

`Nº` | `Documento` | `Seção / Item` | `Página` | `Pergunta` | `Resposta`

Nesta versão não entram relevância, justificativa, premissa nem notas, e ficam de fora as perguntas marcadas `Reter`. Quando a RFP limita o número de perguntas e o caderno excede o limite, entram só as que cabem, pela ordem de relevância; as demais ficam na versão interna, marcadas na coluna `Dentro do limite`. Os números são os mesmos da versão interna, para que as respostas possam ser cruzadas.
