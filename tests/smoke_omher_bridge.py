"""Exercise the installed real Omher bridge using its documented local protocol.

Own test bridge/token; never inspect the desktop application's process credentials.
Run with the managed Hermes Python recorded by start-omher.ps1.
"""
import asyncio
import json
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path

from websockets.asyncio.client import connect

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / '.prototype/omher-acceptance'


async def main():
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / 'sales.csv').write_text('customer,category,amount\nAlice,hardware,120\nBob,software,80\nAlice,hardware,30\n', encoding='utf-8')
    runtime = json.loads((ROOT / '.prototype/omher-runtime.json').read_text(encoding='utf-8-sig'))
    hermes = json.loads((ROOT / '.prototype/settings.json').read_text(encoding='utf-8'))['hermes']
    source = Path(hermes).parent.parent / 'hermes-agent'
    bridge = Path(runtime['executable']).parent / 'bridge/omher_bridge.py'
    token = secrets.token_hex(16)
    env = os.environ.copy()
    env.update(HERMES_HOME=str(ROOT / '.prototype'), OMH_HOME=str(ROOT / '.prototype/omh'),
               OMHER_BRIDGE_TOKEN=token, PYTHONIOENCODING='utf-8', PYTHONUTF8='1')
    env['PATH'] = str(Path(os.environ['LOCALAPPDATA']) / 'omh/bin') + os.pathsep + str(Path(hermes).parent) + os.pathsep + env['PATH']
    started = time.monotonic()
    with (WORK / 'bridge.log').open('w', encoding='utf-8') as log:
        process = subprocess.Popen([runtime['python'], str(bridge), '--port', '0', '--hermes-home', str(ROOT / '.prototype'),
                                    '--hermes-root', str(source), '--exit-on-stdin-eof'],
                                   cwd=ROOT, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=log, text=True, encoding='utf-8')
        try:
            line = await asyncio.wait_for(asyncio.to_thread(process.stdout.readline), 60)
            if not line.startswith('OMHER_BRIDGE_READY '):
                raise RuntimeError('The installed Omher bridge did not become ready; see private bridge.log')
            port = json.loads(line.split(' ', 1)[1])['port']
            print('Installed Omher bridge ready on loopback.', flush=True)
            async with connect(f'ws://127.0.0.1:{port}/?token={token}', max_size=16 * 1024 * 1024) as ws:
                counter = 0
                observed = set()
                async def call(op, **params):
                    nonlocal counter
                    counter += 1
                    ident = str(counter)
                    await ws.send(json.dumps({'id': ident, 'op': op, **params}))
                    async with asyncio.timeout(90):
                        while True:
                            msg = json.loads(await ws.recv())
                            if msg.get('event'):
                                observed.add(msg['event'])
                            if msg.get('id') == ident:
                                if not msg.get('ok'):
                                    raise RuntimeError(f'{op}: {msg.get("error")}')
                                return msg['result']
                hello = await call('hello')
                assert hello['bridge'] == 'real'
                bots = (await call('bots.list'))['bots']
                bot = next(b for b in bots if b['name'] == 'workstation')
                opened = await call('folder.open', bot='workstation', cwd=str(WORK))
                print('Omher connected to workstation using ' + opened['model'], flush=True)
                skills = (await call('skills.list', bot='workstation'))['skills']
                assert any('omh-routing' == s.get('name') for s in skills), 'OMH routing skill not discoverable through Omher'
                prompt = ('Charge le skill installé omh-routing avec skill_view. Lis sales.csv et crée omher-summary.json '
                          'avec les clés total, row_count et by_category (catégorie vers somme). Crée aussi omher-report.md '
                          'en français avec les sommes calculées. Utilise les outils pour écrire les fichiers, puis relis-les '
                          'pour vérifier. Termine par OMHER_REAL_TEST_OK.')
                sent = await call('chat.send', bot='workstation', session=opened['session'], text=prompt, auto_thread=False)
                assert sent.get('input_id')
                deadline = time.monotonic() + 270
                resumed = None
                while time.monotonic() < deadline:
                    try:
                        event = json.loads(await asyncio.wait_for(ws.recv(), 1))
                        if event.get('event'):
                            observed.add(event['event'])
                    except asyncio.TimeoutError:
                        pass
                    if (WORK / 'omher-summary.json').exists() and (WORK / 'omher-report.md').exists():
                        resumed = await call('folder.resume', bot='workstation', cwd=str(WORK), stored=opened['stored'])
                        if not resumed['running']:
                            break
                assert resumed and not resumed['running'], 'Omher task did not finish within budget'
                summary = json.loads((WORK / 'omher-summary.json').read_text(encoding='utf-8-sig'))
                report = (WORK / 'omher-report.md').read_text(encoding='utf-8-sig')
                assert summary.get('total') == 230 and summary.get('row_count') == 3
                assert summary.get('by_category') == {'hardware': 150, 'software': 80}
                assert '230' in report and len(report) > 60
                assert resumed['stored'] == opened['stored'] and resumed['messages'], 'Session reattachment did not preserve history'
                evidence = {'passed': True, 'bridge': hello['bridge'], 'omher_version': hello['version'],
                            'bot': bot['name'], 'model': opened['model'], 'session_id': opened['stored'],
                            'omh_skill_discoverable': True, 'summary': summary, 'session_resume_verified': True,
                            'events': sorted(observed), 'elapsed_seconds': round(time.monotonic() - started, 2),
                            'boundary': 'Terminal test of the installed Omher bridge; no visual UI interaction claimed.'}
                (WORK / 'acceptance.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding='utf-8')
                print(json.dumps(evidence, ensure_ascii=False, indent=2))
        finally:
            process.stdin.close()
            try:
                await asyncio.to_thread(process.wait, 15)
            except subprocess.TimeoutExpired:
                process.terminate()


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    asyncio.run(main())
