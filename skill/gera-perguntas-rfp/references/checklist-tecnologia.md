# Checklist de tecnologia

Leia as seções que correspondem ao que a RFP contrata. Muitas RFPs combinam mais de um bloco (por exemplo, migração para nuvem seguida de sustentação); nesse caso, use todos os que se aplicam e dê atenção às passagens entre eles.

## Sumário

1. Desenvolvimento de software e fábrica
2. Sustentação de aplicações (AMS)
3. Nuvem e migração
4. Infraestrutura, service desk e outsourcing
5. Dados, analytics e IA
6. Implantação de pacotes (ERP, CRM e similares) e SaaS
7. Integração
8. Licenciamento e fornecimento de produtos
9. Requisitos não funcionais comuns

## 1. Desenvolvimento de software e fábrica

- Tamanho do que será construído: lista de funcionalidades, histórias, pontos de função, telas, integrações ou outra unidade que permita estimar.
- Maturidade dos requisitos: detalhados, de alto nível ou a descobrir. Existe fase de descoberta remunerada?
- Métrica de contratação: ponto de função, UST, hora, squad, sprint, preço fechado. Guia de contagem e quem valida a medição.
- Metodologia exigida, papéis do Cliente (dono do produto, áreas de negócio) e sua disponibilidade.
- Arquitetura e pilha tecnológica: obrigatória ou livre; padrões e componentes corporativos a reutilizar.
- Sistemas legados envolvidos: documentação, código-fonte, quem os conhece, qualidade.
- Ambientes (desenvolvimento, homologação, produção): quem provê e mantém, esteira de entrega existente, ferramentas e licenças.
- Testes: tipos exigidos (unitário, integração, desempenho, segurança, acessibilidade), cobertura mínima e quem executa a homologação.
- Migração de dados: volumes, qualidade, número de fontes e quem faz a limpeza.
- Requisitos de experiência do usuário: identidade visual, protótipos existentes, acessibilidade, dispositivos e navegadores suportados.
- Definição de pronto, critérios de aceite e prazo do Cliente para homologar.
- Garantia: prazo, o que cobre e SLA de correção.
- Documentação e transferência de conhecimento exigidas.
- Propriedade do código e uso de componentes de código aberto ou de terceiros.

## 2. Sustentação de aplicações (AMS)

- Inventário de aplicações: quantidade, tecnologia, idade, criticidade, tamanho, número de usuários e documentação disponível.
- Histórico de chamados: volume mensal por tipo (incidente, requisição, dúvida, corretiva, evolutiva), por severidade e por aplicação; backlog atual.
- Tempo médio de atendimento e de resolução atuais.
- Divisão de níveis: quem faz o N1, o N2 e o N3; fronteira com infraestrutura e com fabricantes.
- Evolutivas: banco de horas, capacidade mensal, como são demandadas, estimadas e aprovadas.
- Cobertura horária por aplicação, plantão e sobreaviso.
- Ferramenta de gestão de serviços: qual, de quem é a licença, integrações.
- Transição: duração, sombra, fornecedor atual, critérios de aceite da transição.
- Dívida técnica e problemas conhecidos; quem responde pelo passivo existente.
- Monitoramento e observabilidade existentes.
- Gestão de mudanças e janelas de implantação.

## 3. Nuvem e migração

- Inventário de cargas: servidores, bancos de dados, armazenamento, aplicações, dependências entre elas, sistemas operacionais e versões.
- Provedor de destino: definido ou a propor; contrato e conta existentes; quem paga o consumo de nuvem.
- Estratégia por carga: rehospedar, replataformar, refatorar, substituir, aposentar. Quem decide.
- Requisitos de disponibilidade, RTO e RPO por carga.
- Rede: conectividade com o ambiente local, largura de banda, latência exigida, endereçamento.
- Segurança e conformidade: classificação dos dados, residência de dados, criptografia, gestão de chaves, identidade.
- Janelas de migração, tolerância a indisponibilidade e período de operação paralela.
- Licenciamento de software de terceiros na nuvem (portabilidade de licenças).
- Zona de aterrissagem: existe ou faz parte do escopo.
- Operação após a migração: inclusa? Com que SLAs? Otimização de custos é escopo?
- Desativação do ambiente de origem e destino dos equipamentos.
- Critérios de sucesso da migração e plano de retorno.

## 4. Infraestrutura, service desk e outsourcing

- Inventário: servidores, armazenamento, rede, estações, dispositivos móveis, impressoras, com idade, garantia e contratos de suporte vigentes.
- Usuários atendidos, localidades, idiomas, perfis especiais (executivos, chão de fábrica).
- Volumetria de chamados por canal, categoria, prioridade e horário; taxa de resolução no primeiro contato.
- Canais de atendimento exigidos e ferramenta de gestão de serviços.
- Atendimento presencial: localidades, postos fixos, deslocamento, tempo de chegada.
- Propriedade dos ativos e das licenças; quem repõe peças e equipamentos; estoque de reposição.
- Catálogo de serviços e fronteira com outras torres ou fornecedores.
- Processos de gestão de serviços exigidos (incidentes, problemas, mudanças, configuração, ativos) e maturidade atual.
- Absorção de profissionais ou contratos do fornecedor atual.
- Obsolescência: atualização tecnológica faz parte do escopo? Quem paga?
- Data center: próprio, de terceiros ou nuvem; energia, climatização e segurança física.
- Monitoramento: ferramenta, cobertura e integração.

## 5. Dados, analytics e IA

- Fontes de dados: quantidade, tipos, volumes, frequência de atualização, qualidade e documentação.
- Casos de uso priorizados e resultado esperado de cada um.
- Plataforma: existente ou a propor; licenças e consumo por conta de quem.
- Governança: catálogo, linhagem, donos dos dados, políticas de acesso.
- Dados pessoais e sensíveis: base legal, anonimização, restrições de uso.
- Requisitos de latência (lote, quase tempo real, tempo real).
- Para IA e aprendizado de máquina: dados rotulados disponíveis, métricas de desempenho esperadas, critério de aceite de um modelo, explicabilidade, monitoramento e retreinamento.
- Para IA generativa: modelos permitidos, onde os dados podem ser processados, uso de dados do Cliente para treinamento, limites de custo de consumo, tratamento de erros do modelo e responsabilidade pelo conteúdo gerado.
- Consumidores finais: número de usuários, ferramentas de visualização, capacitação.

## 6. Implantação de pacotes (ERP, CRM e similares) e SaaS

- Módulos e processos no escopo; unidades, empresas e países abrangidos.
- Aderência esperada ao padrão do produto e política para customizações.
- Quantidade e complexidade de integrações, relatórios, formulários, fluxos e extensões.
- Migração de dados: objetos, volumes, histórico, qualidade, cargas de teste.
- Localização fiscal e regulatória.
- Licenças: já adquiridas ou no escopo; métrica; ambientes inclusos.
- Estratégia de implantação: única ou por ondas; operação assistida após a entrada em produção e sua duração.
- Gestão da mudança organizacional e treinamento: público, formato, quem executa.
- Equipe do Cliente: usuários-chave dedicados, disponibilidade e poder de decisão.
- Sistemas a desativar e convivência temporária.
- Sustentação após o projeto: inclusa ou separada.

## 7. Integração

- Lista de sistemas a integrar, com dono, tecnologia, protocolo, formato e documentação das interfaces.
- Sentido, frequência, volume e criticidade de cada integração.
- Plataforma de integração existente ou a fornecer.
- Quem altera o sistema do outro lado e em que prazo.
- Ambientes de teste dos sistemas integrados e dados de teste.
- Tratamento de erros, reprocessamento e monitoramento.

## 8. Licenciamento e fornecimento de produtos

- Especificação: marca e modelo obrigatórios ou equivalência aceita; critérios de equivalência.
- Quantidades, métrica de licenciamento e margem de crescimento.
- Prazo e local de entrega; instalação e configuração inclusas ou não.
- Suporte e garantia do fabricante: nível, duração, quem aciona.
- Modalidade: aquisição perpétua, subscrição, locação; titularidade das licenças.
- Renovação: prazos, preços e condições após o período inicial.
- Compatibilidade com o ambiente existente e requisitos de infraestrutura.
- Treinamento e documentação.
- Exigência de ser parceiro ou revenda autorizada; carta do fabricante.

## 9. Requisitos não funcionais comuns

Qualquer RFP de tecnologia deveria quantificar estes itens. Quando aparecem só como adjetivos, há uma pergunta.

- Disponibilidade: percentual, janela de medição, manutenções programadas.
- Desempenho: tempo de resposta, vazão, usuários simultâneos, carga de pico.
- Escalabilidade: volume inicial e volume-alvo, em que horizonte.
- Continuidade: RTO, RPO, redundância geográfica, testes periódicos.
- Segurança: autenticação, autorização, criptografia, trilhas de auditoria, testes de segurança exigidos.
- Retenção e descarte de dados.
- Observabilidade: métricas, registros e alertas exigidos.
- Acessibilidade, idiomas e compatibilidade de dispositivos.
- Padrões e normas técnicas a cumprir.
