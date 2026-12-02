# INC-01 — diagnóstico da aplicação recebida

## Reprodução
Partir da aplicação original (465b4ef), com banco vazio, .env copiado de .env.example e Compose saudável. No shell bash, definir:

```bash
ask() { curl -s localhost:8000/ask -H "Authorization: Bearer $1" -H "Content-Type: application/json" -d "{\"question\": \"$2\"}"; echo; }
```
```bash
ask tok-ana "Qual o valor do vale-refeição?"
ask tok-bruno "qual é o valor do vale-refeição?"
```

## Observação real
Ana: model, R$ 35,00, fonte vale-refeicao. Bruno: semantic_cache, mesma resposta e fonte da Estrela.

Evidência: [original-diagnostic.json](evidence/original-diagnostic.json), coletada em 2026-12-02 contra 465b4ef. A ordem executada foi INC-01 a INC-06, conforme a evidência; perguntas pessoais já existentes em cache podem não criar outro trace.

## Causa
app/assistant/cache.py: exact_key usa apenas a pergunta; get_semantic consulta toda semantic_cache sem filtro de tenant. main.py consulta ambos antes de recuperar documentos.

## Trecho causal na v1-baseline

Arquivo `app/assistant/cache.py` na tag original:

```python
def exact_key(question: str) -> str:
    return hashlib.sha256(normalize(question).encode()).hexdigest()


def get_exact(question: str) -> dict | None:
    with db.connect() as conn:
        row = conn.execute("SELECT response FROM answer_cache WHERE cache_key = %s",
                           (exact_key(question),)).fetchone()
    return row[0] if row else None
```

## Correção e cobertura

Decisão: [0001-cache](../adr/0001-cache.md).

Itens: `inc01-exact-isolation`, `inc01-semantic-isolation`, `policy-sharing`, `policy-semantic-sharing`.

Na baseline os itens de incidente falham. Na versão corrigida, esses itens passam em production e development; veja [evidências finais](evidence/). As provas negativas verificam app da tag e serviço parado.
