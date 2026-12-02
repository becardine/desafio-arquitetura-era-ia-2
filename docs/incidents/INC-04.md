# INC-04 — diagnóstico da aplicação recebida

## Reprodução
Partir da aplicação original (465b4ef), com banco vazio, .env copiado de .env.example e Compose saudável. No shell bash, definir:

```bash
ask() { curl -s localhost:8000/ask -H "Authorization: Bearer $1" -H "Content-Type: application/json" -d "{\"question\": \"$2\"}"; echo; }
```
```bash
curl -s -X POST localhost:8090/admin/reset
ask tok-daniela "Qual a operadora do plano de saúde?"
ask tok-daniela "As férias coletivas são descontadas do saldo?"
curl -s "localhost:8090/admin/calls?last=10"
```

## Observação real
Ambas origin:model. Chamadas answer com 1.657 e 1.643 input_tokens e cached_tokens=0 em ambas. IDs e custos constam da evidência JSON.

Evidência: [original-diagnostic.json](evidence/original-diagnostic.json), coletada em 2026-12-02 contra 465b4ef. A ordem executada foi INC-01 a INC-06, conforme a evidência; perguntas pessoais já existentes em cache podem não criar outro trace.

## Causa
app/assistant/prompt.py: system_prompt antepõe datetime.now(...).isoformat() ao MANUAL estático. A divergência no início impede o prefixo mínimo de 1.024 tokens. app/CHANGELOG.md registra essa mudança em 12/08.

## Trecho causal na v1-baseline

Arquivo `app/assistant/prompt.py` na tag original:

```python
def system_prompt() -> str:
    now = datetime.now(BRT).isoformat()
    return f"Data e hora atual: {now}\n\n{MANUAL}"
```

## Correção e cobertura

Decisão: [0003-prompt](../adr/0003-prompt.md).

Itens: `inc04-prefix-cache`.

Na baseline os itens de incidente falham. Na versão corrigida, esses itens passam em production e development; veja [evidências finais](evidence/). As provas negativas verificam app da tag e serviço parado.
