#!/usr/bin/env python3
"""Local productivity workstation. Hermes executes tasks; OMH provides workflows."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

import yaml

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

ROOT = Path(__file__).resolve().parent
STATE = ROOT / '.prototype'
PROFILE = STATE / 'profiles' / 'workstation'
OMH_HOME = STATE / 'omh'
RUNS = STATE / 'runs'


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
    temp.replace(path)


def settings():
    path = STATE / 'settings.json'
    if not path.exists():
        raise RuntimeError('Lancez d’abord : py -3 workstation.py setup')
    return json.loads(path.read_text(encoding='utf-8'))


def key_for(config):
    source = config.get('credential_source')
    if source:
        model = yaml.safe_load(Path(source).read_text(encoding='utf-8')).get('model', {})
        if model.get('base_url', '').rstrip('/') == config['base_url']:
            key = model.get('api_key')
            if key and not str(key).startswith('${'):
                return str(key)
    key = os.environ.get('OMNIROUTE_API_KEY')
    if key:
        return key
    raise RuntimeError('Clé introuvable : définir OMNIROUTE_API_KEY dans le terminal du serveur.')


def redact(text, config):
    try:
        key = key_for(config)
        return text.replace(key, '[REDACTED]') if key else text
    except (RuntimeError, OSError):
        return text


def api(config, path):
    req = urllib.request.Request(config['base_url'] + path,
                                 headers={'Authorization': 'Bearer ' + key_for(config)})
    with urllib.request.urlopen(req, timeout=15) as response:
        return json.load(response)


def executable(name):
    found = shutil.which(name)
    if found:
        return found
    if name == 'omh' and os.name == 'nt':
        candidate = Path(os.environ['LOCALAPPDATA']) / 'omh/bin/omh.cmd'
        if candidate.exists():
            return str(candidate)
    raise RuntimeError(f'{name} doit être installé et accessible.')


def environment(config):
    env = os.environ.copy()
    env.update(HERMES_HOME=str(PROFILE), OMH_HOME=str(OMH_HOME),
               OPENAI_BASE_URL=config['base_url'], OPENAI_API_KEY=key_for(config),
               PYTHONIOENCODING='utf-8', PYTHONUTF8='1', TERMINAL_ENV='local')
    # Only the dedicated profile supplies integrations and instructions.
    for name in ('HERMES_PROFILE', 'HERMES_CONFIG', 'HERMES_ENV'):
        env.pop(name, None)
    return env


def omh_command(config, *args):
    return [config['omh'], '--omh-home', str(OMH_HOME), '--hermes-home', str(PROFILE), *args]


def setup(args):
    source = Path(args.hermes_config).expanduser().resolve() if args.hermes_config else None
    native = {}
    if source:
        native = yaml.safe_load(source.read_text(encoding='utf-8')).get('model', {})
    base = args.base_url or os.environ.get('OMNIROUTE_API_BASE_URL') or native.get('base_url')
    if not base:
        raise RuntimeError('Indiquer --base-url http://127.0.0.1:20128/v1 et OMNIROUTE_API_KEY.')
    base = base.rstrip('/')
    if not base.endswith('/v1'):
        base += '/v1'
    parsed = urllib.parse.urlparse(base)
    if parsed.scheme not in ('http', 'https') or not parsed.hostname or parsed.username or parsed.query:
        raise RuntimeError('URL OmniRoute invalide.')
    cfg = {'base_url': base, 'credential_source': str(source) if source else None,
           'hermes': executable('hermes'), 'omh': executable('omh')}
    catalog = {item['id']: item for item in api(cfg, '/models').get('data', [])}
    models = list(catalog)
    def compatible(name):
        item = catalog.get(name, {})
        window = item.get('max_input_tokens') or item.get('context_length')
        return name in catalog and (not isinstance(window, (int, float)) or window >= 64000)
    model = args.model or native.get('default')
    if not compatible(model):
        if args.model:
            raise RuntimeError('Modèle absent ou contexte annoncé inférieur aux 64K requis par Hermes : ' + model)
        model = next((name for name in ('balanced-free', 'kc/nvidia/nemotron-3.5-lightning:free') if compatible(name)), None)
    if not model:
        raise RuntimeError('Choisir un modèle réellement exposé avec --model.')
    cfg['model'] = model
    PROFILE.mkdir(parents=True, exist_ok=True)
    profile_config = PROFILE / 'config.yaml'
    profile = yaml.safe_load(profile_config.read_text(encoding='utf-8')) if profile_config.exists() else {}
    profile.update(model={'default': model, 'provider': 'custom', 'base_url': base, 'api_key': key_for(cfg)},
                   agent={'max_turns': 20, 'run_budget_seconds': 240}, terminal={'backend': 'local'},
                   toolsets=['file', 'terminal', 'skills', 'web', 'delegation'])
    profile_config.write_text(yaml.safe_dump(profile, allow_unicode=True, sort_keys=False), encoding='utf-8')
    env = environment(cfg)
    proc = subprocess.run(omh_command(cfg, 'setup', '--core', '--no-interactive', '--skip-test',
                                     '--profile', 'hermes-retained', '--default-executor', 'hermes',
                                     '--memory-mode', 'review-first'), env=env, cwd=ROOT,
                          capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120)
    if proc.returncode:
        raise RuntimeError(redact(proc.stdout + proc.stderr, cfg))
    # Setup must not silently opt into gateway-only work handoff.
    profile = yaml.safe_load(profile_config.read_text(encoding='utf-8'))
    profile.pop('kanban', None)
    profile_config.write_text(yaml.safe_dump(profile, allow_unicode=True, sort_keys=False), encoding='utf-8')
    save(STATE / 'settings.json', cfg)
    print(f'Prêt : Hermes + OMH → {base} → {model} ({len(models)} routes exposées).')


def doctor():
    cfg = settings()
    catalog = {item['id']: item for item in api(cfg, '/models').get('data', [])}
    models = list(catalog)
    window = catalog.get(cfg['model'], {}).get('max_input_tokens') or catalog.get(cfg['model'], {}).get('context_length')
    proc = subprocess.run(omh_command(cfg, 'doctor', '--no-personal-files', '--no-state-write', '--json'),
                          env=environment(cfg), cwd=ROOT, capture_output=True, text=True,
                          encoding='utf-8', errors='replace', timeout=60)
    try:
        report = json.loads(proc.stdout)
        omh = {'ok': report.get('ok'), 'summary': report.get('summary')}
    except ValueError:
        omh = {'ok': False, 'error': redact(proc.stderr[-1500:], cfg)}
    report = {'endpoint': cfg['base_url'], 'model': cfg['model'],
              'authenticated': True, 'model_exposed': cfg['model'] in models,
              'advertised_context': window,
              'context_compatible': not isinstance(window, (int, float)) or window >= 64000, 'omh': omh}
    save(STATE / 'doctor.json', report)
    return report


def manifest(run):
    results = []
    for path in sorted((run / 'workspace').rglob('*')):
        if '__pycache__' in path.parts:
            continue
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to((run / 'workspace').resolve()):
            continue
        results.append({'path': str(path.relative_to(run / 'workspace')).replace('\\', '/'),
                        'bytes': path.stat().st_size, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
    return results


def create_run(prompt, demo=False):
    run = RUNS / (time.strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:8])
    (run / 'workspace' / 'outputs').mkdir(parents=True)
    (run / 'prompt.txt').write_text(prompt, encoding='utf-8')
    if demo:
        (run / 'workspace' / 'sales.csv').write_text('customer,category,amount\nAlice,hardware,120\nBob,software,80\nAlice,hardware,30\n', encoding='utf-8')
    save(run / 'status.json', {'id': run.name, 'state': 'queued', 'demo': demo, 'created_at': time.time()})
    return run


def interrupt_session(cfg, session_id):
    """Ask the Hermes authority to stop execution before detaching its client."""
    runtime = Path(cfg['hermes']).parent.parent / 'hermes-agent'
    python = runtime / '.venv' / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    if not python.exists():
        return False
    try:
        result = subprocess.run([str(python), str(ROOT / 'scripts/interrupt-session.py'), session_id],
                                cwd=runtime, env=environment(cfg), capture_output=True, timeout=20)
        return result.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def run_task(run, resume=False, cancel=None):
    cfg = settings()
    status = json.loads((run / 'status.json').read_text(encoding='utf-8'))
    if resume and not status.get('session_id'):
        raise RuntimeError('Aucune session Hermes disponible à reprendre.')
    if not resume and status['state'] != 'queued':
        raise RuntimeError('Cette tâche a déjà été lancée. Utiliser resume explicitement.')
    status.update(state='running', started_at=time.time(), model=cfg['model'], endpoint=cfg['base_url'])
    save(run / 'status.json', status)
    prompt = (run / 'prompt.txt').read_text(encoding='utf-8')
    prefix = ('Travaille dans le dossier courant. Utilise les outils réels pour lire, créer et vérifier les fichiers. '
              'Place les livrables dans outputs/. Utilise les workflows OMH pertinents si utiles. '
              'Ne lis pas les secrets ni les dossiers personnels. Réponds en français avec les chemins produits.\n\n')
    if resume:
        prefix += 'Reprends la session : inspecte les fichiers déjà produits avant toute nouvelle écriture.\n'
    (run / 'query.txt').write_text(prefix + prompt, encoding='utf-8')
    command = [cfg['hermes'], 'chat', '--oneshot', '--query-file', str(run / 'query.txt'),
               '--provider', 'custom', '--base-url', cfg['base_url'], '--model', cfg['model'],
               '--format', 'stream-json', '--max-turns', '20',
               '--toolsets', 'file,terminal,skills,web,delegation', '--in', str(run / 'workspace')]
    if resume:
        command += ['--resume', status['session_id']]
    env = environment(cfg)
    env['TERMINAL_CWD'] = str(run / 'workspace')
    events = queue.Queue()
    final = None
    started = time.monotonic()
    try:
        proc = subprocess.Popen(command, cwd=run / 'workspace', env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace')
        def pump(stream, channel):
            for line in stream:
                events.put((channel, line))
            events.put((channel, None))
        for stream, channel in ((proc.stdout, 'stdout'), (proc.stderr, 'stderr')):
            threading.Thread(target=pump, args=(stream, channel), daemon=True).start()
        closed = 0
        with (run / 'events.jsonl').open('a', encoding='utf-8') as log:
            while closed < 2:
                if (cancel and cancel.is_set()) or time.monotonic() - started > 270:
                    interrupted = interrupt_session(cfg, status['session_id']) if status.get('session_id') else False
                    if os.name == 'nt':
                        subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'], capture_output=True)
                    else:
                        proc.terminate()
                    status['state'] = ('cancelled' if cancel and cancel.is_set() else 'timed_out') if interrupted else 'interrupted'
                    status['interruption_confirmed'] = interrupted
                    break
                try:
                    channel, line = events.get(timeout=.2)
                except queue.Empty:
                    continue
                if line is None:
                    closed += 1
                    continue
                if channel == 'stdout':
                    try:
                        event = json.loads(line)
                    except ValueError:
                        continue
                    # Deliberately omit reasoning and text deltas from durable UI logs.
                    if event.get('type') not in ('system', 'tool_use', 'tool_result', 'result'):
                        continue
                    log.write(redact(json.dumps(event, ensure_ascii=False), cfg) + '\n')
                    log.flush()
                    if event.get('session_id'):
                        status['session_id'] = event['session_id']
                        save(run / 'status.json', status)
                    if event.get('type') == 'tool_use':
                        print('Outil : ' + event.get('name', '?'), flush=True)
                    if event.get('type') == 'result':
                        final = event
                else:
                    match = re.search(r'(?:Session:|session_id:)\s+(\S+)', line)
                    if match:
                        status['session_id'] = match.group(1)
                        save(run / 'status.json', status)
                    with (run / 'diagnostics.log').open('a', encoding='utf-8') as diagnostics:
                        diagnostics.write(redact(line, cfg))
        proc.wait(timeout=15)
        if status['state'] == 'running':
            status['state'] = 'completed' if final and proc.returncode == 0 and final.get('exit_code') == 0 and final.get('text') else 'failed'
        if final:
            status['tokens'] = final.get('tokens')
            (run / 'answer.md').write_text(redact(final.get('text', ''), cfg), encoding='utf-8')
            status['error'] = redact(str(final.get('error', '')), cfg)
    except Exception as exc:
        if 'proc' in locals() and proc.poll() is None:
            if status.get('session_id'):
                interrupt_session(cfg, status['session_id'])
            proc.terminate()
        status.update(state='failed', error=redact(str(exc), cfg))
    status.update(elapsed_seconds=round(time.monotonic()-started, 2), finished_at=time.time(), artifacts=manifest(run))
    if status.get('demo') and status['state'] == 'completed':
        status['validation'] = validate_demo(run)
        if not status['validation']['passed']:
            status['state'] = 'validation_failed'
    save(run / 'status.json', status)
    return status


def validate_demo(run):
    try:
        data = json.loads((run / 'workspace/outputs/summary.json').read_text(encoding='utf-8-sig'))
        report = (run / 'workspace/outputs/report.md').read_text(encoding='utf-8-sig')
        ok = data.get('total') == 230 and data.get('row_count') == 3 and data.get('by_category') == {'hardware': 150, 'software': 80} and '230' in report
        events = [json.loads(line) for line in (run / 'events.jsonl').read_text(encoding='utf-8').splitlines()]
        tools = [e.get('name') for e in events if e.get('type') == 'tool_use']
        return {'passed': bool(ok and tools), 'expected_total': 230, 'observed_total': data.get('total'), 'tool_calls': tools}
    except (ValueError, OSError) as exc:
        return {'passed': False, 'error': str(exc)}


DEMO = ('Lis sales.csv avec un outil, calcule les sommes, puis crée outputs/summary.json '
        'avec les clés total (nombre), row_count (nombre), by_category (objet catégories vers sommes). '
        'Crée outputs/report.md en français avec le total et les sommes par catégorie. '
        'Relis tes fichiers pour les vérifier. Ne donne pas simplement le contenu : écris les fichiers.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    init = sub.add_parser('setup')
    init.add_argument('--hermes-config')
    init.add_argument('--base-url')
    init.add_argument('--model')
    sub.add_parser('doctor')
    sub.add_parser('demo')
    run = sub.add_parser('run')
    run.add_argument('prompt')
    resume = sub.add_parser('resume')
    resume.add_argument('run_id')
    serve = sub.add_parser('serve')
    serve.add_argument('--port', type=int, default=8766)
    args = parser.parse_args()
    if args.command == 'setup':
        setup(args)
        return 0
    if args.command == 'doctor':
        report = doctor()
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report['model_exposed'] and report['context_compatible'] and report['omh']['ok'] else 1
    if args.command == 'serve':
        from prototype_server import serve
        serve(args.port)
        return 0
    if args.command == 'resume':
        if '/' in args.run_id or '\\' in args.run_id or args.run_id.startswith('.'):
            raise RuntimeError('Identifiant invalide.')
        run = RUNS / args.run_id
    else:
        run = create_run(DEMO if args.command == 'demo' else args.prompt, args.command == 'demo')
    print('Tâche : ' + run.name, flush=True)
    result = run_task(run, resume=args.command == 'resume')
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result['state'] == 'completed' else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
        print('Erreur : ' + str(exc), file=sys.stderr)
        sys.exit(1)
