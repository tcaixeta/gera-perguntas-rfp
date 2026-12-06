# Lentes de análise

Cada lente procura um tipo de problema. Aplique uma por vez, sobre todos os documentos, anotando os achados brutos com documento, seção, página e trecho literal.

## Sumário

1. Completude
2. Qualidade do texto
3. Consistência
4. Premissas implícitas
5. Risco contratual e comercial
6. Filtro final

## 1. Completude: o que falta para dimensionar e precificar

Esta é a lente mais importante e a mais difícil, porque procura o que **não está escrito**. Use três técnicas em sequência.

**Checklist do especialista.** Percorra os checklists do tema (geral, tecnologia, cibersegurança ou o que você construiu). Para cada item, localize onde a RFP informa aquilo. Se não informa, é um achado de informação ausente. Se informa de forma parcial, anote o que falta.

**Simulação da proposta.** Coloque-se na posição de quem vai preencher a proposta amanhã:

- Para cada linha da planilha de preços: qual é a unidade, qual é a quantidade e qual é o direcionador de custo? Se a linha pede um preço mensal fixo, que volume ele cobre? O que acontece se o volume dobrar?
- Para cada entregável ou serviço do escopo: dá para estimar esforço? Uma estimativa precisa de escopo delimitado, dependências, critério de aceite e definição de pronto. O que não tiver um desses quatro é um achado.
- Para cada exigência de prazo: existe data de início, duração e marco de aceite? Do que o Cliente depende para cumprir a parte dele?
- Para cada SLA: existe métrica, forma de medição, janela, início e fim da contagem, exclusões e consequência?

**Fronteiras.** Todo escopo tem bordas, e é nelas que o preço se perde. Para cada bloco do escopo, procure: o que está explicitamente fora? Onde termina a responsabilidade do Proponente e começa a do Cliente ou de terceiros? Quem fornece ferramentas, licenças, infraestrutura, acessos, ambientes e dados? O que acontece na entrada (transição do fornecedor atual) e na saída (devolução ao fim do contrato)?

Para estimar, registre sempre se uma duração é esforço ou prazo corrido, e se um número é exato, estimado ou teto. Um "aproximadamente" sem faixa é um achado.

## 2. Qualidade do texto: o que está escrito de forma que não dá para cumprir ou medir

Requisito bem escrito é necessário, não ambíguo, completo, singular, viável e verificável. O teste rápido: **dois profissionais poderiam discordar sobre se o requisito foi atendido?** Se sim, há uma pergunta.

| Defeito | Como reconhecer | O que perguntar |
|---|---|---|
| Ambiguidade | Mais de uma leitura razoável; pronome sem referente claro; "e/ou"; "quando aplicável"; "conforme necessário" | Qual das leituras vale, citando as duas |
| Termo vago | Adjetivo sem número: robusto, escalável, rápido, adequado, moderno, flexível, eficiente, amigável, intuitivo, alta disponibilidade, melhores práticas, estado da arte, de mercado, tempestivamente, razoável | A métrica, o valor e a condição de medição |
| Lista aberta | "etc.", "entre outros", "incluindo, mas não se limitando a", "tais como", "e demais" | A lista completa ou o critério que a delimita |
| Requisito composto | Várias obrigações na mesma frase, ligadas por "e", vírgulas ou marcadores sob um único item | Tratar cada obrigação em separado quando uma delas for problemática |
| Não verificável | Não existe teste, inspeção ou demonstração que confirme o atendimento | O critério de aceite e quem o atesta |
| Solução embutida | Impõe o "como" (produto, marca, algoritmo) onde só importa o "o quê" | Se a tecnologia é obrigatória ou se são aceitas equivalentes, e qual a necessidade por trás |
| Número incompleto | Valor sem unidade, tolerância, período ou condição ("99,9%" de quê, medido como, em que janela?) | Unidade, base de cálculo, janela de medição e exclusões |
| Verbo fraco | "suportar", "tratar", "contemplar", "prover", "apoiar" sem dizer o resultado esperado | O que exatamente deve ser entregue |
| Voz passiva sem responsável | "Deverá ser disponibilizado...", "serão realizados..." | Quem é o responsável: Cliente, Proponente ou terceiro |

Outros sinais: requisito com mais de duas linhas costuma ser composto; ausência total de requisitos do tipo "se ocorrer X, então" indica que falhas, exceções e contingência não foram pensadas; obrigação sem justificativa pode ser herança de outra RFP e não se aplicar.

Nem todo termo vago merece pergunta de alta relevância. Um "interface amigável" em um requisito desejável é Baixa; um "alta disponibilidade" que define a arquitetura inteira é Crítica.

## 3. Consistência: o mesmo fato com valores diferentes

Trabalhe sobre a tabela de fatos do mapa da RFP. Agrupe as linhas pelo fato e compare os valores.

Procure, em especial:

- **Números:** quantidades de usuários, dispositivos, sistemas, sites, chamados; percentuais de SLA; valores e tetos.
- **Tempo:** vigência, datas do cronograma do processo, prazos de entrega, tempos de resposta, prazo de pagamento, validade da proposta.
- **Cobertura:** 24x7 em um lugar e horário comercial em outro; presencial em um lugar e remoto em outro.
- **Escopo:** item no termo de referência sem linha correspondente na planilha de preços; linha na planilha sem descrição no escopo; serviço descrito como incluso em um documento e opcional em outro.
- **Termos definidos:** a mesma palavra com definições diferentes ("incidente", "dia útil", "resolução"), ou termo usado com maiúscula sem definição.
- **Referências:** anexo, apêndice, norma interna ou política citados e não fornecidos; numeração de seção que não existe; remissão a cláusula errada.
- **Critérios de avaliação:** pesos que não somam 100%; critério citado sem escala de pontuação; exigência eliminatória descrita como classificatória em outro ponto.
- **Aritmética:** totais que não batem com as parcelas; quantidades da planilha diferentes das do texto.

Ao formular a pergunta de contradição, cite os dois trechos e os dois locais, e pergunte qual prevalece. Verifique antes se a RFP tem cláusula de precedência entre documentos; se tiver, mencione-a e peça confirmação do valor que prevalece por ela, porque a precedência formal nem sempre reflete a intenção do Cliente.

## 4. Premissas implícitas: o que a RFP dá como certo sem dizer

Uma proposta sempre se apoia em premissas. As perigosas são as que ninguém escreveu. Minere em três camadas:

| Camada | O que é | Exemplo |
|---|---|---|
| Superfície | Declarada na RFP, mas sem detalhe | "O Proponente utilizará a ferramenta existente" |
| Convenção de mercado | Normalmente é assim, mas a RFP não confirma | Licenças são do Cliente; acesso remoto por VPN é permitido; horário comercial é o de Brasília |
| Profunda | Ninguém questionou porque parece óbvio | O ambiente está documentado; o fornecedor atual vai cooperar na transição; os dados têm qualidade para migrar |

Perguntas que revelam premissas: Quem paga por isso? Quem é o dono disso? Quem dá acesso, e em quanto tempo? O que já existe e em que estado? O que acontece se o volume mudar? O que acontece se o Cliente atrasar a parte dele? O que acontece com o que existe hoje (pessoas, contratos, ferramentas, dados)?

Classifique cada premissa pela natureza, porque isso orienta a pergunta:

- **Fato documentado:** está escrito na RFP. Não é premissa; não pergunte.
- **Convenção de mercado:** peça confirmação com a interpretação já formulada ("Está correto o entendimento de que...").
- **Suposição do Proponente:** não há base no documento. Pergunte de forma aberta e objetiva.
- **Transferência de risco:** a redação favorece o Cliente ao deixar algo indefinido (escopo aberto, crescimento sem repactuação). Pergunte o limite.

Priorize por **fragilidade × impacto**. Fragilidade: quão fraco é o apoio da premissa nos documentos (de 1, praticamente certo, a 5, puro palpite). Impacto: quanto a proposta muda se a premissa estiver errada (de 1, quase nada, a 5, inviabiliza o preço ou a solução). O produto orienta a relevância, mas é uma ordenação, não uma probabilidade. Não invente premissas só para aumentar o caderno.

## 5. Risco contratual e comercial

Leia a minuta de contrato e as condições comerciais como quem vai assinar. O objetivo não é renegociar o contrato na fase de perguntas, e sim descobrir o que precisa ser esclarecido para precificar o risco. Procure:

- **Responsabilidade:** ilimitada, ou incluindo danos indiretos e lucros cessantes, ou sem relação com o valor do contrato.
- **Multas e glosas:** sem teto, cumulativas, calculadas sobre o valor total em vez do mensal, ou acionadas por métricas que o Proponente não controla.
- **SLA dependente de terceiros:** resolução que depende do Cliente, de fabricante ou de outro fornecedor, sem pausa de contagem.
- **Escopo elástico:** crescimento do ambiente "sem custo adicional", demandas "ilimitadas" ou "sob demanda" dentro de preço fixo.
- **Preço:** reajuste sem índice ou sem periodicidade, preço fixo em contrato longo, moeda e variação cambial para itens importados, tributos não mencionados.
- **Pagamento:** prazo longo, vinculado a aceite sem prazo para o Cliente aceitar, retenções.
- **Rescisão:** sem causa com aviso curto e sem indenização dos investimentos, ou sem regra para a desmobilização.
- **Propriedade intelectual:** cessão total de artefatos, ferramentas e metodologias preexistentes do Proponente.
- **Pessoas:** exigência de dedicação exclusiva, aprovação e substituição de profissionais pelo Cliente, cláusulas de não contratação.
- **Dados e conformidade:** papéis de controlador e operador (LGPD), local de armazenamento, prazo de notificação de incidentes, auditorias pelo Cliente, subcontratação.
- **Garantias e seguros:** garantia de execução, seguro de responsabilidade civil ou cibernética, com valores.
- **Transição e saída:** obrigações ao fim do contrato sem remuneração definida.

Formule como pedido de esclarecimento, não como objeção: "Qual é o limite de responsabilidade aplicável à cláusula X?" funciona na fase de perguntas; "Não aceitamos a cláusula X" pertence à negociação.

## 6. Filtro final

Passe cada achado por estas verificações, na ordem, antes de redigir a pergunta.

1. **A resposta já está no pacote?** Procure o tema em todos os documentos, inclusive na planilha de preços, nos anexos em outro idioma e na minuta. Se estiver, descarte o achado (ou converta em contradição, se os trechos conflitarem).
2. **A resposta muda algo na proposta?** Se nenhuma resposta possível alteraria solução, esforço, preço, prazo ou risco, descarte. Curiosidade não é pergunta de RFP.
3. **É decisão do Proponente?** Escolhas de solução, metodologia e composição de equipe que a RFP deixa livres são do Proponente. Não peça ao Cliente que decida por você; pergunte apenas se houver restrição não declarada.
4. **Já existe pergunta sobre isso?** Una duplicatas, mantendo todas as referências.
5. **A pergunta traz um único questionamento?** Desdobre as que pedem mais de uma coisa, uma por linha, repetindo o contexto.

O que sobrevive vira pergunta. Em geral, sobrevivem: fatos que só o Cliente tem e que alteram o resultado, contradições, limites de obrigações abertas e interpretações com mais de uma leitura plausível.
