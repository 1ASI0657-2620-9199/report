"""Open FinanZen presentation resources, source files and a native CMD test menu."""
import argparse
import os
from pathlib import Path
import subprocess

import utils.transport
import utils.session
ROOT = Path(__file__).resolve().parents[2]
BASE = 'https://finanzen-2620-9199.eastus2.cloudapp.azure.com'
LOCAL = Path(os.environ['LOCALAPPDATA'])


def main(open_guide=True):
    env = dict(os.environ)
    env.pop('ELECTRON_RUN_AS_NODE', None)
    env.pop('NODE_OPTIONS', None)
    chrome = Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
    urls = [BASE + '/', *[BASE + '/services/' + name + '/docs' for name in
            ('financial', 'budgets', 'notifications', 'devices')],
            'https://github.com/1ASI0657-2620-9199/back',
            'https://github.com/1ASI0657-2620-9199/back/actions',
            'https://github.com/1ASI0657-2620-9199/back/commits/main/',
            'https://github.com/1ASI0657-2620-9199/front',
            'https://github.com/1ASI0657-2620-9199/report/tree/main/evidencias/cloud-azure',
            'https://trello.com/b/BIj8fpkf/finanzen-sprint-1']
    profile = LOCAL / 'FinanZen/cloud-evidence-browser'
    subprocess.Popen([str(chrome), '--user-data-dir=' + str(profile), '--remote-debugging-port=9336',
                      '--new-window', *urls], env=env,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    portal = 'https://portal.azure.com/#resource/subscriptions/2f4aa786-de8d-4cf5-8d24-7cfefa39d332/resourceGroups/rg-finanzen-cloud/overview'
    subprocess.Popen([str(chrome), '--new-window', portal], env=env,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    code = LOCAL / 'Programs/Microsoft VS Code/Code.exe'
    files = ['back/compose.yaml', 'back/Dockerfile', 'back/requirements.txt',
             'back/requirements-kafka.txt', 'back/app/repository.py:65',
             'back/app/eventing.py:71', 'back/app/kafka_transport.py:115',
             'back/services/budgets/repository.py:95', 'back/services/devices/repository.py:93',
             'back/services/devices/models.py', 'back/services/devices/adapters.py:13',
             'back/services/notifications/repository.py:132',
             'back/tests/test_sprint_2_3.py:212', 'front/app.js',
             'report/entrega/Guion-Exposicion-FinanZen-Sin-C4.txt']
    if code.is_file():
        # Opening editor files reuses the current window; it does not open a new folder or execute folder tasks.
        subprocess.Popen([str(code), '--reuse-window', '--goto', *[str(ROOT / f) for f in files]], env=env,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    postman = LOCAL / 'Postman/app-12.6.3/Postman.exe'
    if postman.is_file():
        subprocess.Popen([str(postman)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    docker = Path('C:/Program Files/Docker/Docker/Docker Desktop.exe')
    if docker.is_file():
        subprocess.Popen([str(docker)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.Popen([os.environ.get('COMSPEC', 'cmd.exe'), '/d', '/k', str(ROOT / 'back/scripts/EXPO-Pruebas.cmd')],
                     cwd=ROOT / 'back', creationflags=subprocess.CREATE_NEW_CONSOLE)
    os.startfile(str(ROOT / 'report/evidencias/cloud-azure'))
    guide = ROOT / 'report/entrega/Guion-Exposicion-FinanZen-Sin-C4.pdf'
    if open_guide and guide.is_file():
        os.startfile(str(guide))
    print('Opened: app, four Swagger pages, GitHub, CI, commits, Trello, Azure, source files, Postman, Docker and CMD menu.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--sin-pdf', action='store_true')
    main(not parser.parse_args().sin_pdf)
