"""Live terminal-only acceptance for the gateway shared by Hermes Desktop/Webapp.

No browser automation or custom prototype server is used.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / '.prototype/official-webapp'


def main():
    PRIVATE.mkdir(parents=True, exist_ok=True)
    sales = PRIVATE / 'sales.csv'
    if not sales.exists():
        sales.write_text('customer,category,amount\nAlice,hardware,120\nBob,software,80\nAlice,hardware,30\n', encoding='utf-8')
    env = os.environ.copy()
    env.update(HERMES_HOME=str(ROOT / '.prototype/profiles/workstation'),
               OMH_HOME=str(ROOT / '.prototype/omh'), PYTHONIOENCODING='utf-8', PYTHONUTF8='1')
    cfg = json.loads((ROOT / '.prototype/settings.json').read_text(encoding='utf-8'))
    prompt = ('Test officiel Hermes Desktop/OMH par le gateway partagé. Charge le skill installé omh-routing '
              'avec skill_view pour vérifier que OMH est disponible. Délègue à un worker avec delegate_task '
              f'la lecture du CSV {sales.as_posix()} et le calcul des totaux par catégorie et du nombre de lignes. '
              'Le parent doit ensuite vérifier le calcul et créer dans le dossier courant desktop-summary.json '
              'avec total, row_count et by_category (objet catégorie vers somme), puis desktop-report.md en français. '
              'Relis les fichiers avec les outils pour les vérifier. Ne remplace pas une exécution par une description. '
              'Réponds avec les chemins des fichiers et TEST_HERMES_DESKTOP_OK.')
    query = PRIVATE / 'acceptance-query.txt'
    query.write_text(prompt, encoding='utf-8')
    command = [cfg['hermes'], 'chat', '--oneshot', '--query-file', str(query), '--source', 'cli',
               '--format', 'stream-json', '--in', str(PRIVATE), '--max-turns', '20',
               '--toolsets', 'file,terminal,skills,delegation', '--skills', 'omh-routing']
    started = time.monotonic()
    with (PRIVATE / 'gateway-events.jsonl').open('w', encoding='utf-8') as output, \
            (PRIVATE / 'gateway-diagnostics.log').open('w', encoding='utf-8') as error:
        process = subprocess.run(command, cwd=ROOT, env=env, stdout=output, stderr=error, timeout=300)
    events = []
    for line in (PRIVATE / 'gateway-events.jsonl').read_text(encoding='utf-8').splitlines():
        try:
            events.append(json.loads(line))
        except ValueError:
            pass
    final = next((event for event in reversed(events) if event.get('type') == 'result'), None)
    calls = [event for event in events if event.get('type') == 'tool_use']
    names = [event['name'] for event in calls]
    if process.returncode or not final or final.get('exit_code'):
        print(json.dumps({'passed': False, 'error': final.get('error') if final else 'No final result', 'tools': names}))
        return 1
    summary = json.loads((PRIVATE / 'desktop-summary.json').read_text(encoding='utf-8-sig'))
    report = (PRIVATE / 'desktop-report.md').read_text(encoding='utf-8-sig')
    assert summary.get('total') == 230 and summary.get('row_count') == 3
    assert summary.get('by_category') == {'hardware': 150, 'software': 80}
    assert '230' in report and len(report) > 60
    assert 'skill_view' in names and 'delegate_task' in names, names
    evidence = {'passed': True, 'interface': 'official Hermes gateway (terminal test)',
                'session_id': final['session_id'], 'expected_total': 230, 'summary': summary,
                'tools': names, 'delegation_observed': True, 'omh_skill_loaded': True,
                'elapsed_seconds': round(time.monotonic() - started, 2), 'tokens': final.get('tokens')}
    (PRIVATE / 'acceptance.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(evidence, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
