# 0002-derived: Documento, índice e respostas mudam juntos

Nível: solução

Status: aceito

## Contexto
INC-03. DELETE removia documents sem apagar chunks órfãos; publicação e remoção não invalidavam respostas derivadas. O autocommit deixava alterações parciais possíveis.

## Opções consideradas
Invalidar apenas cache não remove o índice revogado. Apagar apenas chunks mantém respostas antigas. Versionar a base na chave seria possível, mas exigiria mais estado e retenção.

## Decisão
Publicação prepara embeddings antes de escrever a nova versão. Uma conexão e transação persistem documento, substituem chunks alterados, removem órfãos e invalidam ambos os caches do tenant. Remoção e reindexação usam a mesma transação. As rotas recebem o summary dessa operação, sem segunda reindexação independente. documents.indexed_hash registra a revisão sincronizada, inclusive quando o Markdown produz zero chunks; republicar/reindexar essa revisão não invalida caches sem necessidade. reindex elimina órfãos e é idempotente.

## Consequências e limites
A invalidação é por empresa, mais ampla que por documento, priorizando correção e simplicidade. Falhas na persistência provocam rollback; falhas na preparação não gravam nada. Concorrência de publicações/perguntas não é coberta neste desafio.

## Evidência
inc03-revoke-cached, inc03-revoke-new, inc03-update; tests/integration_empty_document.py comprova idempotência com zero chunks; tests/integration_knowledge.py injeta falha de embedding e compara documento/chunks/cache no banco real. Baseline: evals/baselines/v1-baseline.json; resultados finais em docs/incidents/evidence/.
