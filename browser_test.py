import tempfile
folder = tempfile.TemporaryDirectory()
import os, sys
os.environ["LABPULSE_DB"] = folder.name + "/test.sqlite3"
from playwright.sync_api import sync_playwright
import subprocess, time
s=subprocess.Popen([sys.executable,'-m','uvicorn','app:app','--port','8174'],stdout=subprocess.DEVNULL)
try:
 with sync_playwright() as pw:
    browser=pw.chromium.launch()
    p=browser.new_page(viewport={'width':1200,'height':850})
    p.set_default_timeout(3500)
    if not p.url.startswith("http"):
        for attempt in range(50):
            import socket
            try:
                socket.create_connection(("127.0.0.1",8174),timeout=.2).close()
                break
            except OSError: time.sleep(.1)
    p.goto('http://127.0.0.1:8174')
    for i,(asset,problem,level) in enumerate([('PC-12','El teclado pierde la conexión','Baja'),('SW-01','Puerto 04 sin enlace','Media'),('PC-12','La pantalla se apaga al iniciar','Alta')]):
        if i==1:p.set_viewport_size({'width':390,'height':844})
        p.fill('[name=asset]',asset)
        p.fill('[name=problem]',problem)
        p.select_option('[name=priority]',level)
        p.click('#create button')
        p.get_by_text(problem).wait_for()
        assert p.evaluate('document.body.scrollWidth<=innerWidth')
        if i==0:
            p.click('article button')
            p.fill('[name=solution]','Se reemplazó el cable USB.')
            p.click("#finish button:last-child")
            p.get_by_text('Solución:',exact=False).wait_for()
    p.reload()
    p.get_by_text("Puerto 04 sin enlace").wait_for()
    p.select_option('#filter','Resueltas')
    p.fill('#search','USB')
    p.get_by_text('Solución:',exact=False).wait_for()
    assert p.locator('article').count()==1
    p.set_viewport_size({'width':1200,'height':850})
    p.goto('http://127.0.0.1:8174')
    p.get_by_text('Puerto 04 sin enlace').wait_for()
    p.screenshot(path='preview.png',full_page=True)
    browser.close()
    print("UI OK")
finally:
 s.terminate()
 s.wait()
