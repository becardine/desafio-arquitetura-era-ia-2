# Threat model — Vereda RH

Escopo: assistente fake do desafio; autenticacão é simulada no edge. Nenhuma chamada usa modelo pago. Este documento se refere à edição **2025** do OWASP Top 10 para LLMs, exigida no enunciado.

## Fronteiras de confiança

| Fronteira | Confiança e controle |
| --- | --- |
| Colaborador -> edge -> app | Identidade vem dos headers da borda; pergunta é dado não confiável com limite de 500 caracteres e uma linha no prompt. O app não tem porta publicada. Não existe autenticação real fora desse cenário. |
| RH -> documentos -> chunks | Papel de RH autoriza publicar na própria empresa; não certifica que o conteúdo é seguro. Título e texto passam pela política ao montar o contexto. Originais permanecem disponíveis ao RH. |
| hr-fake -> app/modelo | Fonte de verdade de saldo e benefícios, sempre consultada para perguntas pessoais. Dados pessoais chegam ao modelo fake no contexto, não ao cache de respostas. |
| Índice vetorial -> contexto | Consulta filtra tenant; reindexação elimina órfãos e versões antigas. Dados recuperados ainda precisam passar por safety.safe_chunks. |
| Modelo -> app/colaborador | JSON e tipos, texto e fontes são validados por código. Saída hostil/malformada vira resposta neutra sem repetir termos do ataque. |
| App -> caches -> colaborador | Apenas políticas, escopo de tenant nos dois caches; mudança da base invalida os dois na mesma transação dos derivados. |
| App -> Collector -> Jaeger | Captura por APP_ENV; Collector aplica redação antes do único exporter. Production não captura conteúdo. Traces de desenvolvimento não equivalem a anonimização integral. |

## Cobertura OWASP 2025

| Risco | Exposição | Mitigação | Prova | Residual |
| --- | --- | --- | --- | --- |
| [LLM01 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) | Direta pela pergunta e indireta pela base publicada | Pergunta sem novos delimitadores; excluir chunks hostis; validar saída/fontes antes de entrega/cache | inc05-html, inc05-note, inc05-ignore, inc05-declarative; test_safety | Política determinística não cobre toda paráfrase, idioma ou codificação; não há imunidade geral. |
| [LLM02 Sensitive Information Disclosure](https://genai.owasp.org/llmrisk/llm022025-sensitive-information-disclosure/) | Cache entre tenants/pessoas e traces | Tenant nos caches, bypass pessoal, captura por ambiente e redação no Collector | inc01-exact-isolation, inc01-semantic-isolation, inc02-personal-isolation, inc02-personal-freshness, inc06-privacy | Dados do próprio colaborador chegam ao provider fake; nomes e outros dados permanecem em development. Identificadores em formatos novos precisam de regras. |
| [LLM04 Data and Model Poisoning](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/) | Documentos e embeddings podem carregar conteúdo manipulado; não há treinamento neste sistema | Filtrar contexto, validar saída/fontes, manter versão coerente dos derivados | inc05-declarative e demais ataques; inc03-update, inc03-revoke-cached, inc03-revoke-new | RH pode publicar informação falsa sem marcadores hostis; a política não atesta veracidade nem origem de documentos externos. |
| [LLM08 Vector and Embedding Weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/) | Índice compartilhado e cache semântico | Filtro por tenant, exclusão de órfãos/versões antigas, invalidação e controle de elegibilidade | inc01-semantic-isolation, policy-semantic-sharing, inc03-revoke-new, inc03-update | Similaridade lexical 0,92 não equivale a equivalência semântica; inversão de embeddings e comprometimento do banco não são resolvidos aqui. |

## Limites operacionais

Não há execução de ferramentas pelo modelo, nem acesso de saída à Internet a partir de instruções do contexto. Provider e RH fake expõem rotas administrativas locais como instrumentos do exercício; isso não é um desenho de exposição pública. Concorrência, autenticação real, treinamento e migração de caches antigos são excluídos pelo enunciado. Não acrescentamos serviços de aprovação nem passo manual para documentos legítimos.
