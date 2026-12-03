"""Read actual Azure resources and remote Docker state without exposing credentials."""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import urllib.request
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'evidencias/cloud-azure'
DEFAULT_AZ = Path.home() / 'AppData/Local/FinanZen/tools/azure-cli-2.94.0/bin/az.cmd'
BASE = 'https://finanzen-2620-9199.eastus2.cloudapp.azure.com'
GROUP = 'rg-finanzen-cloud'
COMPOSE = 'docker compose --env-file .env.azure -f compose.yaml -f compose.azure.yaml'


def azure(*args):
    command = [os.environ.get('FINANZEN_AZ_COMMAND', str(DEFAULT_AZ)), *args, '-o', 'json']
    result = subprocess.run(command, capture_output=True, encoding='utf-8', errors='replace', timeout=180,
                            env={**os.environ, 'PYTHONIOENCODING': 'utf-8', 'AZURE_CORE_NO_COLOR': 'true'})
    if result.returncode:
        raise RuntimeError(result.stderr)
    return json.loads(result.stdout)


def remote(script):
    result = azure('vm', 'run-command', 'invoke', '-g', GROUP, '-n', 'finanzen-vm',
                   '--command-id', 'RunShellScript', '--scripts', 'set -eu; ' + script)
    messages = '\n'.join(item['message'] for item in result['value'])
    print(messages)
    # Run Command can report HTTP success even when the shell command fails.
    for item in result['value']:
        if item.get('code', '').endswith('/failed'):
            raise RuntimeError('Remote command failed')
    return result


def check(case):
    print('FinanZen | Azure for Students | ' + datetime.now(ZoneInfo('America/Lima')).isoformat())
    print('URL: ' + BASE)
    print('Resource group: ' + GROUP)
    if case == 'recursos':
        group = azure('group', 'show', '-n', GROUP, '--query', '{name:name,location:location,state:properties.provisioningState,tags:tags}')
        vm = azure('vm', 'get-instance-view', '-g', GROUP, '-n', 'finanzen-vm', '--query',
                   '{name:name,size:hardwareProfile.vmSize,provisioning:provisioningState,status:instanceView.statuses[].displayStatus}')
        resources = azure('resource', 'list', '-g', GROUP, '--query', '[].{name:name,type:type,location:location}')
        result = {'group': group, 'vm': vm, 'resources': resources}
        print('Group:', group['name'], '|', group['location'], '|', group['state'])
        print('VM:', vm['name'], '|', vm['size'], '|', ', '.join(vm['status']))
        print('Tags:', json.dumps(group['tags']))
        for row in resources:
            print(row['name'].ljust(48), row['type'])
        assert group['state'] == 'Succeeded'
        assert 'VM running' in vm['status']
    elif case == 'configuracion':
        result = remote('cd /opt/finanzen/back; printf "BACK COMMIT: "; git rev-parse HEAD; '
                        'printf "FRONT COMMIT: "; git -C ../front rev-parse HEAD; '
                        + COMPOSE + ' config --images | sort -u; '
                        + COMPOSE + ' config --volumes; '
                        'cat deploy/azure/Caddyfile; cat .env.azure')
    elif case == 'contenedores':
        result = remote('cloud-init status; systemctl is-active finanzen; '
                        'cd /opt/finanzen/back; ' + COMPOSE + ' ps -a --format '
                        "'table {{.Service}}\t{{.State}}\t{{.Status}}'")
    elif case == 'logs':
        result = remote('cd /opt/finanzen/back; ' + COMPOSE +
                        ' logs --no-color --tail 3 financial-records budget-service notification-service device-service')
    elif case == 'health':
        result = {}
        for service in ('financial', 'budgets', 'notifications', 'devices'):
            url = BASE + '/services/' + service + '/health'
            with urllib.request.urlopen(url, timeout=20) as response:
                body = json.load(response)
                status = response.status
            print(service + ': HTTP ' + str(status) + ' ' + json.dumps(body))
            assert status == 200 and body['status'] == 'ok' and body['transport'] == 'kafka'
            assert body['workers'] and all(body['workers'].values())
            with urllib.request.urlopen(BASE + '/services/' + service + '/openapi.json', timeout=20) as response:
                schema = json.load(response)
            print('  OpenAPI:', schema['info']['title'], '| paths:', len(schema['paths']))
            result[service] = {'health': body, 'openapi_title': schema['info']['title'], 'url': url}
    else:
        raise ValueError(case)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / (case + '.json')).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print('RESULTADO: OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', choices=['recursos', 'configuracion', 'contenedores', 'logs', 'health'], required=True)
    check(parser.parse_args().case)
