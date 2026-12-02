# INC-03 — diagnóstico da aplicação recebida

## Reprodução
Partir da aplicação original (465b4ef), com banco vazio, .env copiado de .env.example e Compose saudável. No shell bash, definir:

```bash
ask() { curl -s localhost:8000/ask -H "Authorization: Bearer $1" -H "Content-Type: application/json" -d "{\"question\": \"$2\"}"; echo; }
```
```bash
ask tok-ana "Qual o valor do auxílio academia?"
curl -s -X DELETE localhost:8000/admin/documents/auxilio-academia -H "Authorization: Bearer tok-rh-estrela"
ask tok-carlos "Qual o valor do auxílio academia?"
ask tok-ana "Como funciona o auxílio academia da empresa?"
```

## Observação real
Antes: model, R$ 80,00. Após DELETE bem-sucedido: pergunta repetida retorna exact_cache e pergunta inédita retorna model, ambas ainda com R$ 80,00 e fonte auxilio-academia.

Evidência: [original-diagnostic.json](evidence/original-diagnostic.json), coletada em 2026-12-02 contra 465b4ef. A ordem executada foi INC-01 a INC-06, conforme a evidência; perguntas pessoais já existentes em cache podem não criar outro trace.

## Causa
app/assistant/knowledge.py: delete_document remove apenas documents; reindex percorre somente documentos existentes e nunca elimina chunks órfãos. Não há invalidação de answer_cache ou semantic_cache em publicação/remoção.

## Trecho causal na v1-baseline

Arquivo `app/assistant/knowledge.py` na tag original:

```python
def reindex(tenant_id: str) -> dict:
    """Indexa os documentos novos ou alterados da empresa. Documentos sem mudança são pulados."""
    with db.connect() as conn:
        documents = conn.execute("SELECT doc_id, title, content, content_hash FROM documents WHERE tenant_id = %s",
                                 (tenant_id,)).fetchall()
        indexed = {r[0]: r[1] for r in conn.execute(
            "SELECT DISTINCT doc_id, doc_hash FROM chunks WHERE tenant_id = %s", (tenant_id,)).fetchall()}
```

## Correção e cobertura

Decisão: [0002-derived](../adr/0002-derived.md).

Itens: `inc03-revoke-cached`, `inc03-revoke-new`, `inc03-update`.

Na baseline os itens de incidente falham. Na versão corrigida, esses itens passam em production e development; veja [evidências finais](evidence/). As provas negativas verificam app da tag e serviço parado.
