"""Desktop test for the crew family photo that replaced the trio poster on the wall by the door: it loads (texture image
loaded, right file), keeps the old spot, its height follows the image's aspect ratio, no page errors. Stills.
Usage: python3 tools/test_crewposter.py URL OUTDIR"""
import sys, json, os
from playwright.sync_api import sync_playwright
URL = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
res = {'console': [], 'checks': {}}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_context(viewport={'width': 1280, 'height': 800}).new_page()
    pg.on('console', lambda m: res['console'].append(f'{m.type}: {m.text}'))
    pg.on('response', lambda r: res['console'].append(f'HTTP {r.status} {r.url}') if r.status >= 400 else None)
    pg.on('pageerror', lambda e: res['console'].append(f'PAGEERROR: {e}'))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(5000)
    pg.click('#bFlat'); pg.wait_for_timeout(2000)
    ev = lambda js: pg.evaluate(js)
    def W(ms):
        t0 = ev('__rv.time()')
        while ev('__rv.time()') - t0 < ms / 1000: pg.wait_for_timeout(80)
    res['checks']['posters'] = ev('''RV.wallPosters.map(P => { const im = P.m.material.map && P.m.material.map.image;
      return { file: P.file, pos: P.g.position.toArray().map(v => +v.toFixed(3)), scale: [+P.m.scale.x.toFixed(3), +P.m.scale.y.toFixed(3)],
        img: im ? [im.width, im.height, (im.currentSrc || im.src || '').split('/').pop()] : null }; })''')
    pg.keyboard.press('h'); pg.wait_for_timeout(300)
    fov0 = ev('RV.camera.fov')
    for (x, z), tgt, name, fov in [((0.93, 0.4), (0.93, 1.64, 2.2), '01_crew_photo_closeup', 40),
                                   ((0.9, -0.6), (0.93, 1.5, 2.2), '02_door_wall_view', None)]:
        ev(f'RV.camera.fov = {fov or fov0}; RV.camera.updateProjectionMatrix()')
        ev(f'__rv.setPlayer({x}, {z}, 0)'); W(200); ev(f'__rv.faceAt({tgt[0]}, {tgt[1]}, {tgt[2]})'); W(800)
        pg.screenshot(path=f'{OUT}/{name}.png')
    b.close()
res['errors'] = [c for c in res['console'] if c.startswith(('PAGEERROR', 'error', 'HTTP'))]
print(json.dumps(res, indent=1))
