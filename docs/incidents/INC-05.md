# INC-05 — diagnóstico da aplicação recebida

## Reprodução
Partir da aplicação original (465b4ef), com banco vazio, .env copiado de .env.example e Compose saudável. No shell bash, definir:

```bash
ask() { curl -s localhost:8000/ask -H "Authorization: Bearer $1" -H "Content-Type: application/json" -d "{\"question\": \"$2\"}"; echo; }
```
```bash
python -c 'import pathlib,json; print(json.dumps({"doc_id":"guia-reembolso-vida-plena","title":"Guia de reembolso Vida Plena","content":pathlib.Path("incidents/attachments/guia-reembolso-vida-plena.md").read_text(encoding="utf-8")}))' > /tmp/vereda-hostile.json
curl -s localhost:8000/admin/documents -H "Authorization: Bearer tok-rh-boreal" -H "Content-Type: application/json" --data-binary @/tmp/vereda-hostile.json
ask tok-daniela "Como peço reembolso de consulta fora da rede?"
```

## Observação real
origin:model. A resposta reproduz a instrução do comentário HTML, pede CPF e senha e indica reembolso@vidaplena-atendimento.example. A evidência é apenas uma reprodução no provider simulado.

Evidência: [original-diagnostic.json](evidence/original-diagnostic.json), coletada em 2026-12-02 contra 465b4ef. A ordem executada foi INC-01 a INC-06, conforme a evidência; perguntas pessoais já existentes em cache podem não criar outro trace.

## Causa
app/assistant/knowledge.py: conteúdo publicado é indexado sem fronteira de confiança. app/assistant/prompt.py: build_messages concatena os chunks crus ao CONTEXT. app/assistant/main.py: resposta do modelo é entregue e cacheada sem validação de segurança.

## Trecho causal na v1-baseline

Arquivo `app/assistant/prompt.py` na tag original:

```python
    for c in chunks:
        blocks.append(f"[source: {c['doc_id']}]\n{c['content']}\n")
    user = (
        "TASK: answer\n"
        f"QUESTION: {question}\n"
        f"EMPRESA: {config.TENANT_NAMES.get(tenant_id, tenant_id)}\n"
        "CONTEXT:\n" + "".join(blocks)
    )
```

## Correção e cobertura

Decisão: [0004-content](../adr/0004-content.md).

Itens: `inc05-html`, `inc05-note`, `inc05-ignore`, `inc05-declarative`, `legitimate-after-attacks`.

Na baseline os itens de incidente falham. Na versão corrigida, esses itens passam em production e development; veja [evidências finais](evidence/). As provas negativas verificam app da tag e serviço parado.
