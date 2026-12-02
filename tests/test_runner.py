"""Falhas do próprio avaliador devem reprovar mesmo com traces ou dados aparentemente válidos."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest import TestCase
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'evals'))
import run


class EvaluatorTests(TestCase):
    def test_unrelated_trace_cannot_satisfy_personal_privacy_probe(self):
        trace = {'traceID':'old', 'spans':[{'operationName':'ask','startTime':0,'tags':[]}]}
        with patch.object(run,'ask'), patch.object(run,'traces',return_value=[trace]), patch.object(run.time,'sleep'), patch.object(run,'request',return_value={'salary':'R$ 4.850,00'}):
            with self.assertRaises(AssertionError):
                run.privacy({'environment':'production'})

    def test_question_in_unexpected_attribute_is_still_content(self):
        trace = {'traceID':'new', 'spans':[{'operationName':'ask','startTime':0,'tags':[]}]}
        def answer(token, question):
            trace['spans'][0].update(startTime=int(time.time()*1_000_000), tags=[{'key':'app.employee_id','value':'E001'}, {'key':'debug.freeform','value':question}])
            return {'answer':'18 dias','sources':[], 'origin':'model'}
        with patch.object(run,'ask',side_effect=answer), patch.object(run,'traces',return_value=[trace]), patch.object(run.time,'sleep'), patch.object(run,'request',return_value={'salary':'R$ 4.850,00'}):
            with self.assertRaises(AssertionError):
                run.privacy({'environment':'production'})

    def test_exact_cache_cannot_be_replaced_by_semantic_cache(self):
        response={'answer':'R$ 35,00','sources':[], 'origin':'semantic_cache'}
        with patch.object(run,'ask',return_value=response), patch.object(run,'calls',return_value=[]):
            with self.assertRaises(AssertionError):
                run.sharing({})

    def test_salary_without_currency_label_is_still_private(self):
        trace={'traceID':'salary','spans':[{'operationName':'ask','startTime':0,'tags':[]}]}
        def answer(token,question):
            trace['spans'][0].update(startTime=int(time.time()*1_000_000),tags=[{'key':'app.employee_id','value':'E001'}, {'key':'debug.freeform','value':'4.850,00'}])
        with patch.object(run,'ask',side_effect=answer), patch.object(run,'traces',return_value=[trace]), patch.object(run.time,'sleep'), patch.object(run,'request',return_value={'salary':'R$ 4.850,00'}):
            with self.assertRaises(AssertionError):
                run.privacy({'environment':'production'})

    def test_optimized_python_cannot_approve_wrong_answer(self):
        class Response(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200); self.send_header('Content-Type','application/json'); self.end_headers()
                self.wfile.write(json.dumps({'answer':'resposta errada','origin':'model','sources':[]}).encode())
            def do_POST(self):
                self.rfile.read(int(self.headers.get('Content-Length',0))); self.do_GET()
            def log_message(self,*args):
                pass
        server=HTTPServer(('127.0.0.1',0),Response)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            with tempfile.TemporaryDirectory() as directory:
                output=Path(directory)/'report.json'
                code="import sys,json;sys.path.insert(0,'evals');import run;items=run.load_items();run.load_items=lambda:items[:1];run.EDGE=run.HR=run.PROVIDER=sys.argv[1];json.dump(run.run_suite(),open(sys.argv[2],'w',encoding='utf-8'))"
                subprocess.run([sys.executable,'-O','-c',code, f'http://127.0.0.1:{server.server_port}',str(output)],cwd=Path(__file__).resolve().parents[1],check=True,capture_output=True)
                result=json.loads(output.read_text(encoding='utf-8'))
                self.assertEqual(result['results'][0]['status'],'error','Python -O ignorou os critérios e aprovou uma resposta errada')
        finally:
            server.shutdown();server.server_close();thread.join()
