# Checklist de cibersegurança

Leia as seções que correspondem ao que a RFP contrata. Em serviços de segurança, o preço é dominado por volumetria (eventos, ativos, aplicações), cobertura horária e limites de atuação; a falta de qualquer um desses três costuma ser pergunta Crítica.

## Sumário

1. SOC, MDR e monitoramento
2. SIEM e plataformas de detecção
3. Gestão de vulnerabilidades
4. Testes de intrusão e red team
5. Resposta a incidentes e forense
6. GRC, consultoria e adequação
7. Identidade e acesso
8. Segurança de nuvem, rede e endpoint (fornecimento e operação)
9. Continuidade e recuperação de desastres
10. Conscientização e simulações
11. Exigências de segurança impostas ao fornecedor

## 1. SOC, MDR e monitoramento

- Cobertura: 24x7, horário estendido ou comercial; mesmo regime para monitoramento e para resposta?
- Volumetria: eventos por segundo (médio e pico) ou volume diário de registros em GB; número e tipo de fontes de registros; número de endpoints, servidores, contas de nuvem, dispositivos de rede e aplicações monitoradas.
- Ambientes cobertos: local, nuvem (quais provedores), SaaS, redes industriais, filiais.
- Fronteira de atuação: só detecção e notificação, ou também contenção? Quais ações o SOC pode executar sem aprovação (isolar máquina, bloquear conta, bloquear IP)? Quem aprova as demais e em quanto tempo?
- Níveis: N1, N2 e N3 no escopo? Onde termina o SOC e começa a equipe do Cliente?
- Modelo: SOC dedicado ou compartilhado; analistas alocados no Cliente ou remotos; exigência de operação em território nacional.
- Ferramentas: o Proponente opera as do Cliente ou fornece as suas? De quem são as licenças e quem as renova?
- Casos de uso e regras de detecção: quantidade inicial, quem desenvolve, cadência de ajuste, tratamento de falsos positivos.
- Inteligência de ameaças e caça a ameaças: inclusas? Com que frequência e entregável?
- SLAs: tempo para triagem, para notificação e para contenção, por severidade; de onde conta o tempo (geração do alerta ou abertura do chamado); critérios objetivos de severidade e quem classifica.
- Histórico: volume mensal de alertas e de incidentes confirmados, para dimensionar a equipe.
- Canais de comunicação e escalonamento; contatos do Cliente fora do horário comercial.
- Relatórios: periodicidade, conteúdo e limite para relatórios sob demanda.
- Retenção de registros: prazo em acesso rápido e em arquivo; quem paga o armazenamento.
- Integrações: ferramenta de chamados do Cliente, automação e orquestração.
- Transição: prazo para entrada em operação, período de ajuste, SLAs durante a implantação.

## 2. SIEM e plataformas de detecção

- Plataforma atual: fabricante, versão, modelo de licenciamento (por volume, por evento, por ativo), validade da licença e quem renova.
- Migração de plataforma: no escopo? Regras, painéis, dados históricos e integrações a migrar.
- Arquitetura: local, nuvem ou SaaS; dimensionamento; alta disponibilidade.
- Fontes sem conector nativo e esforço de normalização.
- Crescimento de volume previsto e tratamento do excedente de licença.
- Administração da plataforma (atualizações, saúde, capacidade): de quem é.

## 3. Gestão de vulnerabilidades

- Ativos no escopo: quantidade de IPs, servidores, estações, aplicações web, contêineres, contas de nuvem, dispositivos de rede e de tecnologia operacional.
- Frequência das varreduras por tipo de ativo; autenticadas ou não.
- Ferramenta: existente ou a fornecer; licenças.
- Fronteira: o Proponente só identifica e prioriza, ou também corrige? Quem aplica as correções e com que SLA?
- Critério de priorização (pontuação de severidade, explorabilidade, criticidade do ativo) e quem informa a criticidade dos ativos.
- Janelas para varredura e restrições em produção.
- Tratamento de exceções e aceite de risco.
- Reteste após correção: incluso? Em que prazo?
- Relatórios, indicadores e integração com a gestão de chamados.

## 4. Testes de intrusão e red team

- Objetivo do teste: conformidade, garantia a clientes, validação de controles, simulação de adversário.
- Tipos: externo, interno, aplicação web, API, aplicativo móvel, rede sem fio, engenharia social, físico, nuvem, red team.
- Escopo quantificado: número de IPs, faixas, aplicações, APIs e seus endpoints, perfis de usuário, aplicativos e plataformas.
- Nível de informação: caixa-preta, cinza ou branca; credenciais e documentação fornecidas.
- Frequência e número de ciclos por ano; reteste incluso e em que prazo.
- Ambiente: produção ou homologação; restrições de horário; técnicas proibidas (negação de serviço, exploração destrutiva, pivoteamento).
- Autorizações: quem assina; notificação a provedores de nuvem e a terceiros; sistemas de terceiros excluídos.
- Metodologia e padrão exigidos; escala de classificação de risco.
- Relatório: sumário executivo, detalhes técnicos, evidências, recomendações, formato legível por máquina, apresentação dos resultados.
- Qualificação da equipe: certificações exigidas e quantidade de profissionais.
- Tratamento de achados críticos durante o teste (comunicação imediata).
- Confidencialidade e destruição dos dados obtidos.

## 5. Resposta a incidentes e forense

- Modelo: contrato de retenção com horas pré-pagas, sob demanda ou incluso no SOC; quantidade de horas ou de incidentes cobertos por período e preço do excedente.
- Fases no escopo: preparação, detecção, contenção, erradicação, recuperação, lições aprendidas. O Proponente coordena ou executa?
- SLA de acionamento: tempo para início do atendimento remoto e presencial, por severidade.
- Atendimento presencial: localidades e despesas de deslocamento.
- Forense: coleta e preservação de evidências, cadeia de custódia, análise de memória e de disco, análise de malware; necessidade de laudo com validade jurídica.
- Autoridade para decidir contenção, desligamento de sistemas e comunicação externa.
- Apoio à comunicação com reguladores, titulares de dados e imprensa; apoio jurídico.
- Plano e manuais de resposta existentes; exercícios simulados inclusos e com que frequência.
- Ferramentas disponíveis no ambiente (EDR, captura de tráfego, registros) e acessos de emergência.
- Seguro cibernético do Cliente e exigências da seguradora quanto ao fornecedor.

## 6. GRC, consultoria e adequação

- Normas e marcos de referência do trabalho; objetivo (certificação, auditoria, diagnóstico, adequação).
- Escopo organizacional: unidades, processos, sistemas e localidades; número de entrevistados e de controles.
- Situação atual: políticas existentes, avaliações anteriores, certificações vigentes.
- Entregáveis esperados e nível de detalhe (diagnóstico, plano de ação, políticas redigidas, implantação dos controles).
- Implantação das recomendações: no escopo ou separada.
- Privacidade: inventário de tratamentos, relatórios de impacto, apoio ao encarregado.
- Gestão de riscos de terceiros: número de fornecedores a avaliar e profundidade da avaliação.
- Ferramenta de GRC: existente ou a fornecer.
- Disponibilidade das áreas do Cliente e patrocinador.
- Acompanhamento de auditoria externa: incluso?

## 7. Identidade e acesso

- Número de identidades (colaboradores, terceiros, clientes), de aplicações a integrar e de contas privilegiadas.
- Fontes autoritativas (RH, diretórios) e qualidade dos dados.
- Funcionalidades: autenticação única, multifator, ciclo de vida, governança e recertificação, gestão de acessos privilegiados.
- Protocolos suportados pelas aplicações e quantas exigem conector sob medida.
- Modelo de papéis existente ou a construir.
- Solução: definida ou a propor; licenças.
- Operação após a implantação.

## 8. Segurança de nuvem, rede e endpoint (fornecimento e operação)

- Tecnologias no escopo (firewall, WAF, proteção contra negação de serviço, EDR ou XDR, proteção de correio eletrônico, prevenção de perda de dados, gestão de postura de nuvem, acesso de confiança zero).
- Quantidades: dispositivos, endpoints, usuários, largura de banda, aplicações protegidas, contas de nuvem.
- Especificação: marca obrigatória ou equivalência; requisitos mínimos; compatibilidade com o legado.
- Fornecimento, instalação, migração de regras e políticas, e operação: quais estão no escopo.
- Administração: quem altera regras, com que SLA, e processo de mudança.
- Alta disponibilidade, topologia e localidades.
- Suporte do fabricante e reposição de equipamentos.
- Destino dos equipamentos e licenças atuais.

## 9. Continuidade e recuperação de desastres

- Sistemas no escopo e sua criticidade; RTO e RPO por camada de serviço.
- Análise de impacto no negócio: existe ou faz parte do escopo.
- Estratégia atual e desejada (ativo-ativo, espera aquecida, piloto, backup e restauração).
- Local de recuperação: do Cliente, do Proponente ou em nuvem; quem paga a infraestrutura.
- Replicação e backup: frequência, retenção, cópias isoladas contra ransomware.
- Testes: frequência, abrangência, janelas e critérios de sucesso.
- Como o RTO é medido (a partir da declaração do desastre ou da interrupção).
- Planos e manuais: existentes ou a elaborar; manutenção.

## 10. Conscientização e simulações

- Público: número de pessoas, perfis, idiomas e localidades.
- Formato: plataforma, conteúdo pronto ou sob medida, frequência, trilhas por perfil.
- Simulações de phishing: frequência, complexidade e tratamento de reincidentes.
- Integração com a plataforma de aprendizagem do Cliente.
- Indicadores e relatórios.

## 11. Exigências de segurança impostas ao fornecedor

RFPs de tecnologia e segurança costumam exigir controles do próprio Proponente. Verifique se estão especificados de forma verificável:

- Certificações e relatórios de auditoria exigidos da empresa e seu escopo.
- Questionário de segurança ou avaliação de terceiros a que o Proponente será submetido, e em que momento.
- Direito de auditoria do Cliente: frequência, aviso prévio, abrangência e custos.
- Controles de acesso da equipe do Proponente ao ambiente do Cliente: autenticação multifator, estações gerenciadas, acesso por máquinas de salto, verificação de antecedentes.
- Tratamento dos dados do Cliente: criptografia, segregação, localização, suboperadores, retenção e destruição ao fim do contrato.
- Prazo de notificação de incidentes ocorridos no Proponente.
- Seguro de responsabilidade cibernética: exigência e valor.
- Requisitos de continuidade do próprio serviço do Proponente.
