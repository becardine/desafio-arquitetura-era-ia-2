# Arquitetura confiável do assistente Vereda RH

Data: 2026-12-02. Estado: aprovado pelo usuário; revisão arquitetural independente: pronto para implementar, sem achados críticos ou importantes.

## Intenção e escopo
Implementar integralmente o enunciado do desafio sobre o fork becardine/desafio-arquitetura-era-ia-2, preservando Python 3.12/FastAPI e o contrato HTTP. Entregar evidência real dos seis incidentes, baseline imutável, correções, avaliação determinística, gate local/CI, ADRs e threat model.

Não alterar provider-fake/, hr-fake/, edge/, incidents/ ou app/knowledge_base/. Não acrescentar funcionalidades ou serviços além do Collector. Preservar os itens originais do golden, ambos os caches e a data/hora atual em toda chamada ao modelo.

## Abordagens
A abordagem proposta é evoluir os módulos existentes e acrescentar apenas uma política de conteúdo e a infraestrutura de avaliação necessária. Reescrever a aplicação ou adotar framework de IA viola ou amplia o escopo sem resolver melhor os incidentes. Desligar caches ou depender de instruções no system prompt falha nos critérios de aceite. As decisões abaixo são propostas técnicas do implementador.

## Diagnóstico e sequência obrigatória
1. Subir a aplicação original sem modificar app/ e reproduzir os seis incidentes pela borda; registrar comandos, resultados e a causa no código.
2. Criar suíte com golden, regressões por incidente e quatro ataques; executá-la contra a versão original limpa. Versionar relatório real em evals/baselines/v1-baseline.json e marcar o commit com v1-baseline, mantendo app/ idêntico ao upstream 465b4ef.
3. Implementar observabilidade e correções; executar o gate a cada conjunto de mudanças.
4. Demonstrar gate aprovado na main, reprovado com app/ da tag e reprovado quando o avaliador não executa. Publicar evidências reais de CI aprovado e de regressão intencional em branch/PR separado.

## Cache e estado derivado
Os dois caches terão escopo explícito por tenant. Identificar perguntas pessoais antes de qualquer leitura de cache; não ler nem gravar respostas pessoais, consultando o RH a cada pergunta. Políticas continuam compartilháveis entre colaboradores da mesma empresa. Alterações e remoções invalidam ambos os caches da empresa. Reindexar remove chunks órfãos e substitui integralmente a versão alterada. Transações protegem a atualização dos derivados; concorrência entre requisições está fora do escopo do desafio.

## Prompt e conteúdo hostil
Manter o manual estático no início do system prompt e deslocar data/hora para depois dele, preservando prefixo comum de pelo menos 1.024 tokens. A prova usa chamadas answer distintas e cached_tokens do provider.

A defesa será código fora do modelo, aplicada antes de montar o contexto e antes de entregar/gravar a resposta. Documentos publicados mantêm o contrato e continuam acessíveis ao RH; trechos hostis são excluídos do contexto. A política deve cobrir instruções ao assistente (inclusive títulos/comentários), falsificação de delimitadores e pedidos de credenciais ou dados pessoais para canais externos, inclusive frases declarativas sem instrução ao modelo. Validar saída e fontes para impedir propagação ao usuário e ao cache; eventual fallback é uma mensagem neutra, sem repetir payload. Documentos legítimos entram automaticamente. Não alegar imunidade geral a prompt injection: registrar os limites da política determinística no threat model.

## Observabilidade
Aplicação -> OTLP/HTTP Collector -> Jaeger, serviço vereda-assistant. Spans por cache, retrieval e chamada ao modelo; raiz com tenant e origin. Span do modelo com os quatro atributos GenAI exigidos. APP_ENV é a única opção para captura: production sem conteúdo; development com mensagens system/user completas antes da redação. Collector redige CPF e salário em atributos de conteúdo antes de exportar; testar ambas as modalidades via API do Jaeger e manter data/hora visível em development. Evitar vazamentos também em eventos de erro.

## Avaliação e gate
Runner em Python com avaliadores determinísticos e IDs estáveis, comunicação pela borda para perguntas/publicações; instrumentos adicionais: provider, RH, banco quando necessário e Jaeger. Cada item registra status pass/fail/error, motivo e evidência necessária sem persistir dados pessoais desnecessários. A suíte prepara e restaura documentos e RH alterados; pressupõe banco recém-subido para comparações reproduzíveis. Capturar falhas por item sem mascarar erros, e produzir JSON mesmo quando algum serviço não responde.

Gate compara por ID com baseline versionada: reprovar incidente/ataque falhando, regressão de baseline aprovada, erro de execução e novo item falhando. Mostrar motivo e estados baseline/atual. Workflow em push e pull_request sobe Compose, roda o mesmo gate e conserva relatórios/logs como artifacts. Baseline nunca é regenerada no fluxo da main.

## Documentação e entrega
README com visão geral, comandos exatos para production/development/suíte/gate, seis links de incidentes, observabilidade, regras/relatório do gate e links reais das duas execuções de CI, mapa de ADRs. Seis diagnósticos com comandos, resultado observado, causa, ADR e IDs. Pelo menos seis ADRs com Nível, alternativas, decisão, consequências e prova. Threat model com as seis fronteiras e cobertura de LLM01, LLM02, LLM04 e LLM08, incluindo riscos residuais. Consultar fontes primárias para nomenclaturas externas na elaboração final.

## Ambiente local e validação
A porta 5432 está ocupada por agenticdash-postgres. Não interromper terceiros. Para diagnóstico usar override temporário removendo a publicação da porta do Postgres; manter acesso interno do app. Documentar alternativa opcional para execução local sem prejudicar o comando padrão do avaliador. Verificar subida limpa, golden completo, quatro ataques e documento legítimo, caches exato/semântico, RH atualizado, remoção/edição, prefixo, traces nos dois ambientes, gate negativo e integridade dos diretórios protegidos.

Commits conterão Co-authored-by: Codex <noreply@openai.com>. Trabalhar na main do fork conforme enunciado; branch separada apenas para demonstrar regressão no CI. Revisões por agentes terão checkout próprio e propriedade limitada à leitura. Não fabricar relatórios, links de CI nem resultados.

## Decisões deixadas ao implementador
Nomes finais dos módulos/itens, biblioteca do runner, regex e normalização da política de conteúdo, versão compatível do Collector e detalhes de transação podem ser definidos durante a implementação, mantendo os efeitos observáveis acima. Qualquer limitação material encontrada deve constar na entrega.
