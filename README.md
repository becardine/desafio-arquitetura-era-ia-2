# Vereda RH — do incidente à arquitetura confiável

## Visão geral

Este fork evolui o assistente Python/FastAPI recebido para corrigir seis incidentes silenciosos: vazamento entre empresas e colaboradores, conhecimento revogado, custo de prefixo, conteúdo hostil na base e dados pessoais em traces. As mudanças preservam as rotas e o fluxo fake, com cache exato e semântico, RH atualizado e defesa determinística fora do modelo.

A avaliação passa pela borda e compara cada item com uma baseline real da aplicação original, publicada na tag [v1-baseline](https://github.com/becardine/desafio-arquitetura-era-ia-2/tree/v1-baseline). O Collector é a única adição de serviço e a única saída dos traces para o Jaeger. Não é necessária chave paga.

## Como rodar

Pré-requisitos: Git, Docker com Compose v2 e Python 3.12 para suíte/gate. Comandos abaixo em bash/WSL, na raiz do clone. Não interrompa serviços de terceiros para liberar portas.

### Production — ambiente inicial e gate

```bash
cp .env.example .env
docker compose up -d --build --wait
curl --fail localhost:8000/health
python evals/gate.py
```

Production é o padrão. Para repetir avaliações com os mesmos dados iniciais, antes do comando de subida use `docker compose down -v` — isso remove os dados **deste projeto**. O schema é criado em banco vazio; alterações de schema requerem volume limpo. Não execute duas suítes em paralelo.

### Development — mensagens no trace com redação

```bash
docker compose down -v
APP_ENV=development docker compose up -d --build --wait
python evals/gate.py --environment development
```

Para voltar:

```bash
docker compose down -v
APP_ENV=production docker compose up -d --build --wait
```

`APP_ENV` é interpolado no Compose; nenhuma mudança no código é necessária. A limpeza também evita misturar traces de ambientes diferentes no Jaeger em memória. No PowerShell use `$env:APP_ENV='development'` antes da subida, e depois `$env:APP_ENV='production'` para voltar.

### Portas ocupadas

O avaliador usa as portas padrão 8000, 8090, 8091, 5432 e 16686. Se já existe Postgres na 5432, preserve-o e use um override local:

```bash
cat > /tmp/vereda-local.yaml <<'YAML'
services:
  postgres:
    ports: !reset []
YAML
docker compose -f compose.yaml -f /tmp/vereda-local.yaml up -d --build --wait
```

Use o mesmo par `-f` nos comandos de subida/descida. O app continua acessando `postgres:5432` internamente; a suíte não depende da porta do banco no host.

### Suíte, testes e uso

```bash
python evals/run.py
python evals/run.py --output evals/reports/current.json
python -m unittest discover -s tests
docker compose exec -T app python - < tests/integration_knowledge.py
docker compose exec -T app python - < tests/integration_empty_document.py
python tests/integration_telemetry.py
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-ana'   -H 'Content-Type: application/json'   -d '{"question":"Quantos dias de férias eu tenho?"}'
```

A suíte grava um JSON por execução em `evals/reports/`, ou no caminho passado por `--output`. O estado completo e os avaliadores estão descritos em [evals/README.md](evals/README.md). [Provider fake](provider-fake/README.md) e [RH fake](hr-fake/README.md) documentam os instrumentos de prova. Jaeger: [localhost:16686](http://localhost:16686). Tokens: tok-ana, tok-carlos, tok-bruno, tok-daniela, tok-rh-estrela e tok-rh-boreal.

## Incidentes

- [INC-01](docs/incidents/INC-01.md): caches de políticas isolados por empresa, com reuso legítimo preservado.
- [INC-02](docs/incidents/INC-02.md): perguntas pessoais não reutilizam respostas e consultam o saldo atual.
- [INC-03](docs/incidents/INC-03.md): documento, índice e caches mudam juntos em transação.
- [INC-04](docs/incidents/INC-04.md): manual estático antes da data/hora permite prefix caching.
- [INC-05](docs/incidents/INC-05.md): filtrar contexto e validar saída impede os quatro ataques demonstrados.
- [INC-06](docs/incidents/INC-06.md): captura por ambiente e redação no Collector antes do Jaeger.

## Observabilidade

O serviço mantém o nome `vereda-assistant`. Pipeline: app -> OTLP/HTTP `otel-collector:4318` -> `jaeger:4318`; o Collector não precisa de porta publicada no host. Configuração: [otel/config.yaml](otel/config.yaml).

| Span | Atributos e função |
| --- | --- |
| ask | app.tenant_id, app.employee_id, app.origin; app.safety.filtered_chunks e total de tokens quando chega ao modelo |
| cache | consulta exata/semântica e app.cache.eligible na primeira consulta; perguntas pessoais fazem bypass |
| retrieval | recuperação dos chunks do tenant; é filho da mesma requisição |
| model | gen_ai.request.model, gen_ai.usage.input_tokens, gen_ai.usage.output_tokens, gen_ai.usage.cache_read.input_tokens |

Em production não há pergunta, mensagens ou resposta nos traces. Em development, `gen_ai.input.messages` contém system e user, incluindo data/hora atual; app.question, app.prompt e app.answer também são capturados. O Collector redige CPF formatado e valores monetários em formato brasileiro, inclusive em atributos de eventos e status; a regra monetária ampla remove também benefícios nos traces. O conteúdo enviado ao modelo não é alterado por essa redação. Não há exporter de debug com conteúdo. Detalhes e limites: [ADR 0005](docs/adr/0005-telemetry.md) e [threat model](docs/threat-model.md).

## Gate e CI

```bash
python evals/gate.py
```

O comando executa a suíte e compara IDs com `evals/baselines/v1-baseline.json`. Reprova regressão de item que passava, incidente/ataque que ainda falha, item novo falhando e erro de execução. IDs ausentes/duplicados, status inválido e relatório vazio também reprovam. Cada falha mostra baseline, estado atual e motivo. Python com `-O`/`PYTHONOPTIMIZE` é rejeitado porque desabilitaria assertions dos avaliadores. Código de saída 0: aprovado; diferente de zero: reprovado. JSON contém resultados individuais, ambiente, evidências e `gate.passed`/`gate.failures`.

Baseline: 27 itens, 14 aprovados e 13 falhas esperadas, sem errors. A aplicação na tag é idêntica ao upstream. A main tem 29 itens e acrescenta as provas de trace completo e de consulta legítima ao próprio CPF, exigidas como novas; a baseline não é regenerada.

O [workflow](.github/workflows/quality.yml) roda em push e pull_request em production e development, preservando relatórios/logs como artifacts.

- Execução aprovada na main: [CI aprovado na main](https://github.com/becardine/desafio-arquitetura-era-ia-2/actions/runs/46951883011)
- Execução reprovada por regressão intencional: [CI reprovado pelo INC-01](https://github.com/becardine/desafio-arquitetura-era-ia-2/actions/runs/46952374869)
- [PR de demonstração — não integrar](https://github.com/becardine/desafio-arquitetura-era-ia-2/pull/1).

### Provas negativas locais

Com a main commitada e sem alterações locais em app/:

```bash
docker compose down -v
git checkout --no-overlay v1-baseline -- app
docker compose up -d --build --wait
python evals/gate.py --output evals/reports/app-v1.json # deve reprovar
git checkout --no-overlay main -- app
docker compose down -v
docker compose up -d --build --wait
docker compose stop app
python evals/gate.py --output evals/reports/app-stopped.json # deve reprovar com error
docker compose up -d --wait app
```

A troca é somente de app/: Compose e Collector permanecem atuais. A redação pode continuar funcionando na rodada original, mas as correções que pertencem à aplicação devem falhar. Esses comandos descartam alterações locais em app/; parta de árvore limpa. Resultados reais estão em [docs/incidents/evidence/](docs/incidents/evidence/).

## Mapa de decisões

| ADR | Nível | Resumo |
| --- | --- | --- |
| [0001](docs/adr/0001-cache.md) | solução | Cache por empresa e bypass pessoal |
| [0002](docs/adr/0002-derived.md) | solução | Atualização transacional dos derivados |
| [0003](docs/adr/0003-prompt.md) | software | Prefixo estável com data/hora atual |
| [0004](docs/adr/0004-content.md) | solução | Defesa nas fronteiras de contexto e saída |
| [0005](docs/adr/0005-telemetry.md) | solução | Captura por ambiente e redação no Collector |
| [0006](docs/adr/0006-gate.md) | software | Gate pareado e falhas explícitas |

[Desenho aprovado](docs/superpowers/specs/2026-12-02-vereda-design.md), [plano](docs/superpowers/plans/2026-12-02-vereda.md) e [threat model](docs/threat-model.md). Os limites da política determinística e os riscos residuais são declarados; a entrega não afirma imunidade geral contra prompt injection.
