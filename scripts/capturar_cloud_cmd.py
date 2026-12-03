"""Capture native CMD evidence of the real Azure deployment."""
from pathlib import Path
import capturar_terminal_cmd as native

ROOT = Path(__file__).resolve().parents[1]
native.OUTPUT = ROOT / 'evidencias/cloud-azure/cmd'
native.CASES = {
    '01-recursos-azure': ['python ..\\report\\scripts\\verificar_cloud_azure.py --case recursos'],
    '02-configuracion-cloud': ['python ..\\report\\scripts\\verificar_cloud_azure.py --case configuracion'],
    '03-contenedores-cloud': ['python ..\\report\\scripts\\verificar_cloud_azure.py --case contenedores'],
    '04-health-openapi-cloud': ['python ..\\report\\scripts\\verificar_cloud_azure.py --case health'],
    '05-logs-cloud': ['python ..\\report\\scripts\\verificar_cloud_azure.py --case logs'],
}

if __name__ == '__main__':
    for name in native.CASES:
        native.capture(name, ROOT.parent / 'back')
