# 0001-cache: Chave e política do cache de respostas

Nível: solução

Status: aceito

## Contexto
INC-01 e INC-02. As respostas eram indexadas somente pela pergunta, e as leituras precediam a detecção de perguntas pessoais. Isso vazou políticas entre empresas e reutilizou saldo individual.

## Opções consideradas
Desligar caches eliminaria o reuso exigido. Incluir colaborador na chave ainda deixaria o saldo desatualizado após alteração no RH. TTL não garante a próxima consulta atualizada.

## Decisão
As duas tabelas e suas consultas têm tenant_id. A chave exata é hash da serialização de tenant e pergunta normalizada. Perguntas pessoais são identificadas antes de qualquer leitura e nunca são lidas nem gravadas nos caches. O RH é consultado em toda pergunta pessoal. Políticas podem ser reaproveitadas entre colaboradores da mesma empresa; cache semântico mantém 0,92.

## Consequências e limites
Perguntas pessoais custam uma nova chamada; mudanças documentais provocam misses conforme ADR 0002. O detector por palavras-chave recebido continua com os limites explicitamente fora de escopo do enunciado. Não há migração de cache antigo: iniciar com volume limpo.

## Evidência
inc01-exact-isolation, inc01-semantic-isolation, inc02-personal-isolation, inc02-personal-freshness, policy-sharing, policy-semantic-sharing. Baseline: evals/baselines/v1-baseline.json; resultados finais em docs/incidents/evidence/.
