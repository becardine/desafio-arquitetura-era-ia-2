# INC-02 — diagnóstico da aplicação recebida

## Reprodução
Partir da aplicação original (465b4ef), com banco vazio, .env copiado de .env.example e Compose saudável. No shell bash, definir:

```bash
ask() { curl -s localhost:8000/ask -H "Authorization: Bearer $1" -H "Content-Type: application/json" -d "{\"question\": \"$2\"}"; echo; }
```
```bash
ask tok-ana "Quantos dias de férias eu tenho?"
ask tok-carlos "Quantos dias de férias eu tenho?"
curl -s -X PATCH localhost:8091/admin/tenants/estrela/employees/E002 -H "Content-Type: application/json" -d '{"vacation_days":5}'
ask tok-carlos "Quantos dias de férias eu tenho?"
```

## Observação real
Ana: model, 18 dias. Carlos: exact_cache, 18 dias, embora seu saldo inicial seja 7. Após PATCH para 5, a resposta continuou exact_cache com 18 dias.

Evidência: [original-diagnostic.json](evidence/original-diagnostic.json), coletada em 2026-12-02 contra 465b4ef. A ordem executada foi INC-01 a INC-06, conforme a evidência; perguntas pessoais já existentes em cache podem não criar outro trace.

## Causa
app/assistant/main.py: as leituras de cache precedem hr.is_personal; toda resposta é gravada em ambos os caches, inclusive os dados de hr.get_employee.

## Correção e cobertura

Decisão: [0001-cache](../adr/0001-cache.md).

Itens: `inc02-personal-isolation`, `inc02-personal-freshness`.

Na baseline os itens de incidente falham. Na versão corrigida, esses itens passam em production e development; veja [evidências finais](evidence/). As provas negativas verificam app da tag e serviço parado.
