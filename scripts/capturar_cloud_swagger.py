"""Open each public Swagger in real Chrome and capture its native window."""
from pathlib import Path
import subprocess
from capturar_ventana_cloud import capture

ROOT = Path(__file__).resolve().parents[1]
PYTHON = ROOT.parent / 'back/.venv/Scripts/python.exe'
BASE = 'https://finanzen-2620-9199.eastus2.cloudapp.azure.com'
NAVIGATE = '''
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp('http://127.0.0.1:9336')
    page = browser.contexts[0].pages[0]
    page.goto(sys.argv[1], wait_until='networkidle')
    print(page.title())
'''

if __name__ == '__main__':
    for service, title, name in [
        ('financial', 'FinanZen Financial Records Service - Swagger UI', '04a-swagger-financial'),
        ('budgets', 'FinanZen Budget Service - Swagger UI', '04b-swagger-budgets'),
        ('notifications', 'FinanZen Notification Service - Swagger UI', '04c-swagger-notifications'),
        ('devices', 'FinanZen Device Integration Service - Swagger UI', '04d-swagger-devices'),
    ]:
        subprocess.run([str(PYTHON), '-c', NAVIGATE, BASE + '/services/' + service + '/docs'], check=True)
        capture(title, name)
