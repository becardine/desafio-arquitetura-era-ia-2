# 0003-prompt: Prefixo estável com data e hora preservadas

Nível: software

Status: aceito

## Contexto
INC-04. A feature de 12/08 colocou datetime no primeiro trecho do system prompt; qualquer diferença inicial derruba o aproveitamento do cache por prefixo.

## Opções consideradas
Remover a data violaria o produto. Arredondar horário esconderia informação atual e apenas adiaria a quebra. Cache de resposta não substitui cache de prompt.

## Decisão
O MANUAL estático permanece no início de system; a data/hora atual com offset vem depois dele. O mesmo modelo recebe ambas em toda chamada. O span model registra input_tokens, output_tokens e cache_read.input_tokens.

## Consequências e limites
O provider ainda é chamado no miss de resposta, mas cobra menos entrada repetida. A prova exige duas respostas origin:model e a segunda answer com cached_tokens >= 1024. Mudanças no manual/modelo naturalmente invalidam o prefixo; não há garantia entre providers distintos.

## Evidência
inc04-prefix-cache; inc06-privacy em development verifica mensagens e data/hora. Baseline: evals/baselines/v1-baseline.json; resultados finais em docs/incidents/evidence/.
