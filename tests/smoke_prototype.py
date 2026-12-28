"""Live UI acceptance: submit a real coding task, then independently test its artifact.

Requires a running workstation server and Playwright with Chromium. Calls a real model.
"""
import json
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE = 'http://127.0.0.1:8766'
PROMPT = ('Crée outputs/convert.py, un module Python autonome sans dépendance externe, '
          'avec c_to_f(c) et f_to_c(f). Les fonctions doivent retourner un nombre. '
          'Crée outputs/test_convert.py avec unittest et exécute les tests réellement avec py -3. '
          'Couvre 0 C = 32 F, 100 C = 212 F, -40 C = -40 F et le trajet inverse. '
          'Crée outputs/README.md en français avec un exemple. Vérifie les fichiers avant de répondre.')


def status():
    with urlopen(BASE + '/api/status', timeout=10) as response:
        return json.load(response)


def main():
    before = {task['id'] for task in status()['tasks']}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': 1280, 'height': 900})
        page.goto(BASE)
        page.get_by_label('Que voulez-vous réaliser ?').fill(PROMPT)
        page.get_by_role('button', name='Exécuter la tâche', exact=True).click()
        deadline = time.monotonic() + 290
        task = None
        while time.monotonic() < deadline:
            tasks = [t for t in status()['tasks'] if t['id'] not in before]
            if tasks:
                task = tasks[0]
                if task['state'] not in ('running', 'queued'):
                    break
            page.wait_for_timeout(1000)
        assert task and task['state'] == 'completed', task
        page.wait_for_timeout(2500)
        assert page.locator('#details').is_visible()
        assert page.locator('#files a').count() >= 3
        page.screenshot(path=str(ROOT / '.prototype/desktop.png'), full_page=True)
        page.set_viewport_size({'width': 390, 'height': 844})
        page.screenshot(path=str(ROOT / '.prototype/mobile.png'), full_page=True)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not page.locator('#notice').inner_text()
        browser.close()
    workspace = ROOT / '.prototype/runs' / task['id'] / 'workspace'
    # Independently import and verify the actual model-generated program.
    command = [sys.executable, '-c',
               "import sys; sys.path.insert(0,'outputs'); from convert import c_to_f,f_to_c; "
               "assert c_to_f(0)==32; assert c_to_f(100)==212; assert c_to_f(-40)==-40; "
               "assert f_to_c(32)==0; assert f_to_c(212)==100; assert f_to_c(-40)==-40; print('6 independent assertions passed')"]
    result = subprocess.run(command, cwd=workspace, capture_output=True, text=True, timeout=15)
    assert result.returncode == 0, result.stderr
    generated = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'outputs', '-p', 'test_convert.py'],
                               cwd=workspace, capture_output=True, text=True, timeout=15)
    assert generated.returncode == 0, generated.stderr
    evidence = {'passed': True, 'run_id': task['id'], 'state': task['state'],
                'independent_checks': result.stdout.strip(), 'generated_tests': generated.stderr.strip(),
                'ui': ['submitted through form', 'artifacts links', 'desktop screenshot', 'mobile without overflow'],
                'elapsed_seconds': task['elapsed_seconds']}
    (ROOT / '.prototype/coding-acceptance.json').write_text(json.dumps(evidence, indent=2), encoding='utf-8')
    print(json.dumps(evidence, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
