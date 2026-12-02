from assistant import cache, db, knowledge
TENANT='eval-empty'
try:
    knowledge.upsert_document(TENANT,'empty','Somente título','# Título\n## Seção')
    cache.put_exact(TENANT,'política',{'answer':'preservar cache','sources':[]})
    summary=knowledge.reindex(TENANT)
    assert summary['indexed']==[], 'Documento sem chunks é reindexado mesmo sem mudança'
    assert cache.get_exact(TENANT,'política') is not None, 'Reindex idempotente apagou cache'
    print('PASS documento sem chunks: reindex idempotente preservou cache')
finally:
    with db.connect() as conn:
        for table in ['chunks','documents','answer_cache','semantic_cache']:
            conn.execute(f'DELETE FROM {table} WHERE tenant_id=%s',(TENANT,))
