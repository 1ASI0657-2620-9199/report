"""Capture the deployed frontend with its public URL visible in real Chrome."""
from pathlib import Path
import subprocess
from capturar_ventana_cloud import capture

ROOT = Path(__file__).resolve().parents[1]
PYTHON = ROOT.parent / 'back/.venv/Scripts/python.exe'
BASE = 'https://finanzen-2620-9199.eastus2.cloudapp.azure.com/'
NAVIGATE = '''
import sys
from playwright.sync_api import sync_playwright, expect
with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp('http://127.0.0.1:9336')
    page = browser.contexts[0].pages[0]
    page.goto(sys.argv[1], wait_until='networkidle')
    expect(page.locator('#userIdLabel')).to_have_text('demo-user')
    expect(page.locator(sys.argv[2])).to_contain_text(sys.argv[3], timeout=20000)
    page.locator('h1').click()
    print(page.title())
'''

if __name__ == '__main__':
    for route, title, selector, expected in [
        ('dashboard', 'Tu resumen financiero', '#transactionRows', 'Compra de demostracion cloud'),
        ('budgets', 'Tus presupuestos', '.budget-card', '90'),
        ('notifications', 'Tus alertas', '#notificationList', 'Tu presupuesto se acerca al límite'),
        ('devices', 'Tus dispositivos', '#telemetrySummary', '1.5 kWh'),
    ]:
        subprocess.run([str(PYTHON), '-c', NAVIGATE, BASE + '#' + route, selector, expected], check=True)
        capture(title + ' | FinanZen', '08-front-' + route)
