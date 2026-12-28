"""Live cancellation and persistence check against the local workstation."""
import json
import re
import time
from pathlib import Path
from urllib.request import Request, urlopen

BASE = 'http://127.0.0.1:8766'


def main():
    token = re.search(r"const token='([^']+)'", urlopen(BASE).read().decode()).group(1)
    def post(route, data):
        request = Request(BASE + route, json.dumps(data).encode(),
                          headers={'Content-Type': 'application/json', 'X-Workstation-Token': token})
        return json.load(urlopen(request, timeout=15))
    def task(run_id):
        return next(t for t in json.load(urlopen(BASE + '/api/status'))['tasks'] if t['id'] == run_id)
    existing = json.load(urlopen(BASE + '/api/status'))['tasks']
    assert any(t['state'] == 'completed' for t in existing), 'Persistent completed tasks missing'
    run_id = post('/api/run', {'prompt': 'Utilise les outils pour créer vingt fichiers texte numérotés dans outputs/, un par un, puis vérifie chaque fichier.'})['id']
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        current = task(run_id)
        if current.get('session_id'):
            break
        time.sleep(.5)
    assert current.get('session_id'), current
    post('/api/cancel', {})
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        current = task(run_id)
        if current['state'] not in ('running', 'queued'):
            break
        time.sleep(.5)
    assert current['state'] == 'cancelled' and current['interruption_confirmed'], current
    evidence = {'passed': True, 'id': run_id, 'state': current['state'],
                'native_interruption_confirmed': current['interruption_confirmed'],
                'previous_completed_tasks_present': True}
    target = Path(__file__).resolve().parents[1] / '.prototype/lifecycle-acceptance.json'
    target.write_text(json.dumps(evidence, indent=2), encoding='utf-8')
    print(json.dumps(evidence, indent=2))


if __name__ == '__main__':
    main()
