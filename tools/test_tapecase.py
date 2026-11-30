"""Desktop test for the cassette case of 'The People v. Roomba King' lying on the board behind the tape row: it loads,
sits on the board (rays down hit the board, not floating), overlaps nothing, the three cassettes are at their homes, and the
court cassette still plays from the boombox. Close-up stills of the shelf and the boombox.
Usage: python3 tools/test_tapecase.py URL OUTDIR"""
import sys, json, os
from playwright.sync_api import sync_playwright
URL = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
res = {'console': [], 'checks': {}}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_context(viewport={'width': 1280, 'height': 800}).new_page()
    pg.on('console', lambda m: res['console'].append(f'{m.type}: {m.text}'))
    pg.on('response', lambda r: res['console'].append(f'HTTP {r.status} {r.url}') if r.status >= 400 else None)
    pg.on('pageerror', lambda e: res['console'].append(f'PAGEERROR: {e}'))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(4000)
    pg.click('#bFlat'); pg.wait_for_timeout(2000)
    ev = lambda js: pg.evaluate(js)
    def W(ms):
        t0 = ev('__rv.time()')
        while ev('__rv.time()') - t0 < ms / 1000: pg.wait_for_timeout(80)
    res['checks']['case'] = ev('RV.tapeCase && RV.tapeCase._debug()')
    res['checks']['tape_homes'] = ev('RV.tape.TAPES.map(T => [T.id, +T.cs.position.distanceTo(T.HOME_P).toFixed(4)])')
    res['checks']['geometry'] = ev('''(() => { RV.scene.updateMatrixWorld(true); const G = RV.tapeCase.group; const mine = new Set(); G.traverse(o => mine.add(o));
      const B = new THREE.Box3().setFromObject(G.children[0]); const hits = [];
      RV.scene.traverse(o => { if (!o.isMesh || mine.has(o) || !o.visible || (o.material && o.material.visible === false)) return; const bx = new THREE.Box3().setFromObject(o);
        if (!bx.isEmpty() && bx.intersectsBox(B)) { const i = bx.clone().intersect(B); const s = i.getSize(new THREE.Vector3()); if (s.x > 0.002 && s.y > 0.002 && s.z > 0.002) hits.push([o.name || (o.parent && o.parent.name) || o.geometry.type, s.toArray().map(v => +v.toFixed(3))]); } });
      const rc = new THREE.Raycaster(); rc.camera = RV.camera; const under = [];
      for (const [dx, dz] of [[-0.03, -0.05], [0.03, -0.05], [-0.03, 0.05], [0.03, 0.05], [0, 0]]) { const o = G.localToWorld(new THREE.Vector3(dx, 0, dz)); rc.set(o, new THREE.Vector3(0, -1, 0)); rc.far = 0.1;
        const h = rc.intersectObjects(RV.scene.children, true).filter(i => !mine.has(i.object) && i.object.visible && !(i.object.material && i.object.material.visible === false))[0];
        under.push(h ? +(o.y - h.point.y).toFixed(4) : null); }
      return { box: [B.min.toArray().map(v => +v.toFixed(3)), B.max.toArray().map(v => +v.toFixed(3))], overlaps: hits, height_above_hit: under }; })()''')
    pg.keyboard.press('h'); pg.wait_for_timeout(300)
    # close-ups: standing in front of the shelf, the view narrowed (fov) like leaning in
    shots = [((1.87, 0.84, -2.08), (1.87, -1.45), '01_case_closeup', 14),
             ((2.0, 0.88, -2.03), (1.95, -1.3), '02_shelf_and_boombox', 32),
             ((2.14, 1.03, -1.99), (2.2, -1.4), '03_boombox_top_tape', 16),
             ((2.05, 0.95, -2.0), (1.6, -0.6), '04_standing_view', None)]
    fov0 = ev('RV.camera.fov')
    for tgt, (x, z), name, fov in shots:
        ev(f'RV.camera.fov = {fov or fov0}; RV.camera.updateProjectionMatrix()')
        ev(f'__rv.setPlayer({x}, {z}, 0)'); W(200); ev(f'__rv.faceAt({tgt[0]}, {tgt[1]}, {tgt[2]})'); W(700); pg.screenshot(path=f'{OUT}/{name}.png')
    ev(f'RV.camera.fov = {fov0}; RV.camera.updateProjectionMatrix()')
    # the court cassette still plays: click it, then the boombox
    ev('__rv.setPlayer(2.0, -1.1, 0)'); W(200); ev('__rv.faceAt(2.14, 0.97, -2.0)'); W(500)
    at = lambda js: ev('(() => { const c = new THREE.Vector3(); (' + js + ').getWorldPosition(c); return __rv.projectPt(c.x, c.y, c.z); })()')
    P = at('RV.tape.TAPES[2].cs'); pg.mouse.click(P['x'], P['y']); pg.wait_for_timeout(800)
    Pb = ev('(() => { const c = RV.tape.bb.localToWorld(new THREE.Vector3(0.15, 0.09, 0.06)); return __rv.projectPt(c.x, c.y, c.z); })()')
    pg.mouse.click(Pb['x'], Pb['y']); pg.wait_for_timeout(3500)
    t1 = ev('RV.tape.audio.currentTime'); pg.wait_for_timeout(2500)
    res['checks']['court_plays'] = dict(src=ev('RV.tape.audio.currentSrc'), t1=t1, t2=ev('RV.tape.audio.currentTime'), paused=ev('RV.tape.audio.paused'), state=ev('RV.tape._debug()'))
    pg.screenshot(path=f'{OUT}/05_court_in_deck.png')
    b.close()
res['errors'] = [c for c in res['console'] if c.startswith(('PAGEERROR', 'error', 'HTTP'))]
print(json.dumps(res, indent=1))
