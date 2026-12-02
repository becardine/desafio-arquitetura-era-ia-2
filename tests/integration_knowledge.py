"""Execute dentro do container app, com banco real. Injeta só a falha de embedding."""
from assistant import cache, db, knowledge, llm

TENANT = 'eval-transaction'
DOC = 'rollback-proof'
knowledge.upsert_document(TENANT, DOC, 'Anterior', 'O auxílio de transporte é de R$ 40,00.')
knowledge.reindex(TENANT)
cache.put_exact(TENANT, 'transporte', {'answer': 'R$ 40,00', 'sources': []})


def snapshot():
    with db.connect() as conn:
        return (
            conn.execute('SELECT title, content_hash FROM documents WHERE tenant_id=%s', (TENANT,)).fetchall(),
            conn.execute('SELECT doc_hash, content FROM chunks WHERE tenant_id=%s ORDER BY ordinal', (TENANT,)).fetchall(),
            conn.execute('SELECT response FROM answer_cache WHERE tenant_id=%s', (TENANT,)).fetchall(),
        )


before = snapshot()
real_embed = llm.embed

def fail_embedding(_):
    raise RuntimeError('falha controlada de embedding')

try:
    llm.embed = fail_embedding
    try:
        knowledge.upsert_document(TENANT, DOC, 'Alterado', 'O auxílio de transporte é de R$ 90,00.')
        knowledge.reindex(TENANT)
    except RuntimeError:
        pass
    else:
        raise AssertionError('Falha de embedding não foi propagada')
    assert snapshot() == before, 'Falha de embedding deixou documento, índice ou cache incoerentes'
    print('PASS atomicidade: documento, chunks e cache preservados após erro de embedding')
finally:
    llm.embed = real_embed
    with db.connect() as conn:
        for table in ['documents', 'chunks', 'answer_cache', 'semantic_cache']:
            conn.execute(f'DELETE FROM {table} WHERE tenant_id=%s', (TENANT,))
