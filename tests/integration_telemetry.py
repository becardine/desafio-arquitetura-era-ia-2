"""Prova independente do Collector, inclusive se uma captura futura incluir PII por engano."""
import json
from pathlib import Path
import subprocess
import time
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
SPAN_NAME = 'collector-redaction-proof-' + str(time.time_ns())
code = '''
import json
from assistant import telemetry
from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode
telemetry.setup()
with telemetry.tracer.start_as_current_span("collector-redaction-proof") as span:
    span.set_attribute("test.arbitrary", "999.888.777-66 R$ 12.345,67")
    span.set_attribute("test.serialized", json.dumps({"content": "prefix\\n999.888.777-66 12.345,67"}))
    span.set_attribute("test.adjacent", "prefix999.888.777-66sufixo12.345,67fim")
    span.add_event("event 999.888.777-66", {"exception.message": "R$ 12.345,67 999.888.777-66"})
    span.set_status(Status(StatusCode.ERROR, "999.888.777-66 R$ 12.345,67"))
trace.get_tracer_provider().force_flush()
'''
code = code.replace('collector-redaction-proof', SPAN_NAME)
subprocess.run(['docker','compose','exec','-T','app','python','-'],input=code,text=True,encoding='utf-8',cwd=ROOT,check=True)
deadline = time.monotonic() + 15
while True:
    with urlopen('http://localhost:16686/api/traces?service=vereda-assistant&limit=500',timeout=10) as response:
        traces = json.load(response)['data']
    found = [t for t in traces if any(s['operationName']==SPAN_NAME for s in t['spans'])]
    if found:
        encoded=json.dumps(found,ensure_ascii=False)
        assert '999.888.777-66' not in encoded and '12.345,67' not in encoded, 'Collector deixou PII em atributos/eventos/status'
        assert '[CPF REDIGIDO]' in encoded and '[VALOR REDIGIDO]' in encoded, 'Prova não observou redação efetiva'
        print('PASS Collector: atributos, eventos e status redigidos; trace',found[0]['traceID'])
        break
    if time.monotonic() >= deadline:
        raise AssertionError('Trace sintético não chegou ao Jaeger')
    time.sleep(.3)
