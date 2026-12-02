# 0005-telemetry: Captura por ambiente e redação antes do Jaeger

Nível: solução

Status: aceito

## Contexto
INC-06. Pergunta, contexto com CPF/salário e resposta eram capturados incondicionalmente em production e enviados diretamente ao Jaeger.

## Opções consideradas
Remover toda observabilidade prejudica o suporte. Redigir apenas no app não protege uma captura adicionada por engano. Capturar tudo em production e só redigir CPF/salário ainda expõe o restante do conteúdo.

## Decisão
APP_ENV é a única chave para captura: production não inclui pergunta/prompt/resposta; development inclui mensagens system e user em gen_ai.input.messages, além de pergunta/prompt/resposta. App exporta OTLP/HTTP exclusivamente ao serviço otel-collector; só ele encaminha ao Jaeger. transform/redact redige CPF formatado e valores monetários brasileiros sem depender de fronteiras de palavra (para cobrir JSON serializado e valores adjacentes a texto), em strings de atributos, nomes/status de spans, recursos e eventos; erro de transformação não libera o trace. A regex monetária é ampla e também redige benefícios para não depender de nomes de campos. Não há exporter debug com payload.

## Consequências e limites
Spans ask, cache, retrieval e model preservam causalidade. ask traz app.tenant_id e app.origin; model tem os quatro atributos GenAI. A aplicação evita registrar conteúdo arbitrário de exceções. Outros formatos de identificadores/valores e atributos numéricos novos exigem evolução da política; nomes e dados de RH ainda visíveis em development não são anonimizados integralmente. Acesso/retencão do backend real permanecem responsabilidade operacional.

## Evidência
tests/integration_telemetry.py envia PII sintética em atributos, eventos, status, JSON serializado e texto adjacente; inc06-privacy correlaciona a pergunta pessoal nova com seu trace e busca conteúdo também fora dos atributos conhecidos nos dois ambientes, trace-model-stages; configuração otel/config.yaml; atributos conforme OpenTelemetry. Baseline: evals/baselines/v1-baseline.json; resultados finais em docs/incidents/evidence/.
