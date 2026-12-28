"""Loopback UI for the Hermes workstation, with persistent task artifacts."""
import json
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

import workstation as ws


def serve(port):
    config = ws.settings()
    token = secrets.token_urlsafe(32)
    lock = threading.Lock()
    cancellation = threading.Event()
    active = {}
    ws.RUNS.mkdir(parents=True, exist_ok=True)
    # A server restart must not replay side effects or pretend the task succeeded.
    for path in ws.RUNS.glob('*/status.json'):
        status = json.loads(path.read_text(encoding='utf-8'))
        if status['state'] in ('running', 'queued'):
            status['state'] = 'interrupted'
            ws.save(path, status)

    def execute(run, resume=False):
        try:
            ws.run_task(run, resume=resume, cancel=cancellation)
        except Exception as exc:
            status = json.loads((run / 'status.json').read_text(encoding='utf-8'))
            status.update(state='failed', error=ws.redact(str(exc), config))
            ws.save(run / 'status.json', status)
        finally:
            active.clear()
            lock.release()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reply(self, code, data, content_type='application/json; charset=utf-8', attachment=False):
            payload = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode('utf-8')
            self.send_response(code)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(payload)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
            if attachment:
                self.send_header('Content-Disposition', 'attachment')
            self.end_headers()
            self.wfile.write(payload)

        def valid_host(self):
            return self.headers.get('Host') in (f'127.0.0.1:{port}', f'localhost:{port}')

        def do_GET(self):
            if not self.valid_host():
                return self.reply(403, {'error': 'Host refusé'})
            route = urlparse(self.path).path
            if route == '/':
                html = (ws.ROOT / 'web/index.html').read_text(encoding='utf-8').replace('__TOKEN__', token)
                return self.reply(200, html.encode('utf-8'), 'text/html; charset=utf-8')
            if route == '/api/status':
                tasks = []
                for path in sorted(ws.RUNS.glob('*/status.json'), reverse=True)[:100]:
                    status = json.loads(path.read_text(encoding='utf-8'))
                    run = path.parent
                    status['answer'] = (run / 'answer.md').read_text(encoding='utf-8') if (run / 'answer.md').exists() else ''
                    status['prompt'] = ws.redact((run / 'prompt.txt').read_text(encoding='utf-8'), config)
                    status['tools'] = []
                    if (run / 'events.jsonl').exists():
                        for line in (run / 'events.jsonl').read_text(encoding='utf-8').splitlines():
                            try:
                                event = json.loads(line)
                                if event.get('type') == 'tool_use':
                                    status['tools'].append(event.get('name'))
                            except ValueError:
                                pass
                    tasks.append(status)
                health = ws.STATE / 'doctor.json'
                return self.reply(200, {'endpoint': config['base_url'], 'model': config['model'], 'tasks': tasks,
                                       'busy': bool(active), 'health': json.loads(health.read_text(encoding='utf-8')) if health.exists() else None})
            if route.startswith('/artifacts/'):
                parts = route.split('/', 3)
                if len(parts) != 4:
                    return self.reply(404, {'error': 'Fichier introuvable'})
                run_id, relative = unquote(parts[2]), unquote(parts[3])
                if '/' in run_id or '\\' in run_id or run_id.startswith('.'):
                    return self.reply(403, {'error': 'Chemin refusé'})
                root = (ws.RUNS / run_id / 'workspace').resolve()
                path = (root / relative).resolve()
                if not path.is_relative_to(root) or not path.is_file():
                    return self.reply(404, {'error': 'Fichier introuvable'})
                return self.reply(200, path.read_bytes(), 'application/octet-stream', attachment=True)
            return self.reply(404, {'error': 'Route introuvable'})

        def do_POST(self):
            if not self.valid_host() or self.headers.get('X-Workstation-Token') != token:
                return self.reply(403, {'error': 'Requête refusée'})
            origin = self.headers.get('Origin')
            if origin and origin not in (f'http://127.0.0.1:{port}', f'http://localhost:{port}'):
                return self.reply(403, {'error': 'Origine refusée'})
            try:
                length = int(self.headers.get('Content-Length', '0'))
                if not 0 < length <= 32000:
                    return self.reply(400, {'error': 'Requête vide ou trop longue'})
                data = json.loads(self.rfile.read(length))
                if not isinstance(data, dict):
                    raise ValueError('Objet JSON attendu')
                route = urlparse(self.path).path
                if route == '/api/cancel':
                    cancellation.set()
                    return self.reply(200, {'ok': True})
                if route not in ('/api/run', '/api/demo', '/api/resume'):
                    return self.reply(404, {'error': 'Route introuvable'})
                if not lock.acquire(blocking=False):
                    return self.reply(409, {'error': 'Une tâche est déjà en cours'})
                try:
                    if route == '/api/resume':
                        run_id = str(data.get('id', ''))
                        if '/' in run_id or '\\' in run_id or run_id.startswith('.') or not run_id:
                            raise ValueError('Identifiant invalide')
                        run = ws.RUNS / run_id
                        status = json.loads((run / 'status.json').read_text(encoding='utf-8'))
                        if not status.get('session_id'):
                            raise ValueError('Cette tâche ne possède pas de session Hermes')
                    else:
                        prompt = ws.DEMO if route == '/api/demo' else data.get('prompt', '')
                        if not isinstance(prompt, str) or not prompt.strip():
                            raise ValueError('Saisissez une tâche')
                        run = ws.create_run(prompt, demo=route == '/api/demo')
                    cancellation.clear()
                    active['id'] = run.name
                    threading.Thread(target=execute, args=(run, route == '/api/resume'), daemon=True).start()
                except Exception:
                    lock.release()
                    raise
                return self.reply(202, {'id': run.name})
            except (ValueError, OSError) as exc:
                return self.reply(400, {'error': ws.redact(str(exc), config)})

    class LocalServer(ThreadingHTTPServer):
        allow_reuse_address = False
    server = LocalServer(('127.0.0.1', port), Handler)
    print(f'Workstation ouverte sur http://127.0.0.1:{port}', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        cancellation.set()
    finally:
        server.server_close()
