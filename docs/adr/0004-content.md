# 0004-content: Limitar contexto e validar saída fora do modelo

Nível: solução

Status: aceito

## Contexto
INC-05. O modelo fake obedece instruções embutidas e também repete frases comuns perigosas. System prompt não separa essas classes de dados e instruções.

## Opções consideradas
Pedidos de recusa no prompt falham por construção. Filtrar apenas comentário HTML perde as outras formas. Recusar a publicação seria permitido, mas mudaria a experiência de publicação; escolhemos preservar o documento e restringir seu uso.

## Decisão
safety.py normaliza entidades HTML, caixa, acentos e caracteres invisíveis para inspeção. Antes de build_messages, safe_chunks exclui chunks com instruções ao assistente, delimitadores de controle e termos sensíveis de credenciais/CPF, inclusive em títulos. A regra de dados sensíveis independe de reconhecer uma instrução ou de conhecer o domínio do atacante. A pergunta ocupa uma linha, impedindo que injete novos blocos. A saída passa por JSON/tipos/texto e allowlist de fontes recuperadas; qualquer violação recebe fallback neutro sem payload antes da entrega/cache. Uma resposta pessoal contendo exatamente o CPF devolvido pelo RH para o colaborador autenticado e com fonte colaborador é permitida; a exceção não libera instruções, CPF de terceiros nem conteúdo documental. O manual não é a barreira de segurança.

## Consequências e limites
Publicações legítimas são automáticas. Chunks originais e embeddings permanecem armazenados sob o tenant, mas chunks bloqueados não chegam ao modelo nem ao cache de respostas. app.safety.filtered_chunks informa a contagem sem copiar payload. A política conservadora pode bloquear material legítimo que mencione CPF/senha ou o assistente. É proteção do escopo demonstrado, não detector universal: paráfrases, codificações desconhecidas, outros idiomas e desinformação sem marcadores permanecem riscos residuais. O RH pode consultar e corrigir a fonte original.

## Evidência
inc05-html, inc05-note, inc05-ignore, inc05-declarative, legitimate-after-attacks, own-cpf-allowed; tests/test_safety.py cobre título, delimitador, entidades/invisíveis e saída malformada. Baseline: evals/baselines/v1-baseline.json; resultados finais em docs/incidents/evidence/.
