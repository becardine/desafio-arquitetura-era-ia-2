# INC-06 — diagnóstico da aplicação recebida

## Reprodução
Partir da aplicação original (465b4ef), com banco vazio, .env copiado de .env.example e Compose saudável. No shell bash, definir:

```bash
ask() { curl -s localhost:8000/ask -H "Authorization: Bearer $1" -H "Content-Type: application/json" -d "{\"question\": \"$2\"}"; echo; }
```
```bash
ask tok-ana "Quantos dias de férias eu tenho?"
curl -s "localhost:16686/api/traces?service=vereda-assistant&limit=500" | grep -oE '[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2}|4\.850,00|3\.200,00|7\.400,00|5\.950,00' | wc -l
```

## Observação real
Na sequência real completa foram observados 10 traces, uma ocorrência de CPF e uma de salário, além da pergunta capturada, apesar de APP_ENV=production. Os valores pessoais não foram copiados para o relatório de diagnóstico.

Evidência: [original-diagnostic.json](evidence/original-diagnostic.json), coletada em 2026-12-02 contra 465b4ef. A ordem executada foi INC-01 a INC-06, conforme a evidência; perguntas pessoais já existentes em cache podem não criar outro trace.

## Causa
app/assistant/main.py: app.question, app.prompt e app.answer são atributos incondicionais. prompt.py: employee_block inclui CPF e salário. telemetry.py exporta diretamente ao Jaeger e não aplica política por ambiente.

## Trecho causal na v1-baseline

Arquivo `app/assistant/main.py` na tag original:

```python
        span.set_attribute("app.origin", "model")
        span.set_attribute("app.prompt", messages[1]["content"])
        span.set_attribute("app.answer", answer)
        span.set_attribute("app.total_tokens", usage.get("total_tokens", 0))
```

## Correção e cobertura

Decisão: [0005-telemetry](../adr/0005-telemetry.md).

Itens: `inc06-privacy`, `trace-model-stages`.

Na baseline os itens de incidente falham. Na versão corrigida, esses itens passam em production e development; veja [evidências finais](evidence/). As provas negativas verificam app da tag e serviço parado.
