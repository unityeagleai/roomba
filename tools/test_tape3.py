"""Desktop test for the third cassette ('The People v. Roomba King') lying on top of the silver boombox: it sits on the
boombox top clear of the handle and antenna; the other two cassettes are still where they were; click it, then the
boombox: it slides in and the court case plays and advances; clicking the podcast cassette sends it home; the court case
resumes where it was when swapped back in; the pause key stops it; a VR-style select grabs it.
Usage: python3 tools/test_tape3.py URL OUTDIR"""
import sys, json, os
from playwright.sync_api import sync_playwright
URL = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
res = {'console': [], 'checks': {}}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_context(viewport={'width': 960, 'height': 540}).new_page()
    pg.on('console', lambda m: res['console'].append(f'{m.type}: {m.text}'))
    pg.on('response', lambda r: res['console'].append(f'HTTP {r.status} {r.url}') if r.status >= 400 else None)
    pg.on('pageerror', lambda e: res['console'].append(f'PAGEERROR: {e}'))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(3500)
    pg.click('#bFlat'); pg.wait_for_timeout(1500)
    ev = lambda js: pg.evaluate(js)
    st = lambda: ev('RV.tape._debug()')
    real = lambda ms: pg.wait_for_timeout(ms)
    def W(ms):
        t0 = ev('__rv.time()')
        while ev('__rv.time()') - t0 < ms / 1000: pg.wait_for_timeout(80)
    res['checks']['load'] = st()
    res['checks']['homes'] = ev('RV.tape.TAPES.map(T => [T.id, T.HOME_P.toArray().map(v => +v.toFixed(3)), +T.cs.position.distanceTo(T.HOME_P).toFixed(4)])')
    res['checks']['geometry'] = ev('''(() => { RV.scene.updateMatrixWorld(true); const T = RV.tape.TAPES[2]; const mine = new Set(); T.cs.traverse(o => mine.add(o));
      const B = new THREE.Box3().setFromObject(T.cs.children[0]); const hits = [];
      RV.scene.traverse(o => { if (!o.isMesh || mine.has(o) || !o.visible || (o.material && o.material.visible === false)) return; const bx = new THREE.Box3().setFromObject(o);
        if (!bx.isEmpty() && bx.intersectsBox(B)) { const i = bx.clone().intersect(B); const s = i.getSize(new THREE.Vector3()); if (s.x > 0.002 && s.y > 0.002 && s.z > 0.002) hits.push([o.name || o.geometry.type, s.toArray().map(v => +v.toFixed(3))]); } });
      const rc = new THREE.Raycaster(); rc.camera = RV.camera; const under = [];
      for (const [dx, dy] of [[-0.045, -0.028], [0.045, -0.028], [-0.045, 0.028], [0.045, 0.028], [0, 0]]) { const o = T.cs.localToWorld(new THREE.Vector3(dx, dy, 0)); rc.set(o, new THREE.Vector3(0, -1, 0)); rc.far = 0.1;
        const h = rc.intersectObjects(RV.scene.children, true).filter(i => !mine.has(i.object) && i.object.visible && !(i.object.material && i.object.material.visible === false))[0];
        under.push(h ? [(h.object.parent && h.object.parent.name) || h.object.name, +(o.y - h.point.y).toFixed(4)] : null); }
      return { box: [B.min.toArray().map(v => +v.toFixed(3)), B.max.toArray().map(v => +v.toFixed(3))], overlaps: hits, under }; })()''')
    C = ev('(() => { const b = RV.tape.bb.position; return [b.x - 0.1, b.y + 0.14, b.z]; })()')
    FACE = f'__rv.faceAt({C[0]:.3f}, {C[1]:.3f}, {C[2]:.3f})'
    for i, (x, z, tag) in enumerate([(1.6, -0.9, 'close'), (0.35, 1.45, 'from_start'), (2.0, -1.45, 'very_close')]):
        ev(f'__rv.setPlayer({x}, {z}, 0)'); W(150); ev(FACE); W(500); pg.screenshot(path=f'{OUT}/0{i}_{tag}.png')
    ev('__rv.setPlayer(2.0, -1.1, 0)'); W(150); ev(FACE); W(400)
    def at(js):
        return ev('(() => { const c = new THREE.Vector3(); (' + js + ').getWorldPosition(c); return __rv.projectPt(c.x, c.y, c.z); })()')
    P_ct = at('RV.tape.TAPES[2].cs'); P_pod = at('RV.tape.TAPES[1].cs')
    P_box = ev('(() => { const c = RV.tape.bb.localToWorld(new THREE.Vector3(0.15, 0.09, 0.06)); return __rv.projectPt(c.x, c.y, c.z); })()')
    pg.mouse.click(P_ct['x'], P_ct['y']); real(700); res['checks']['click_court'] = st(); pg.screenshot(path=f'{OUT}/03_holding_court.png')
    pg.mouse.click(P_box['x'], P_box['y']); real(3500); res['checks']['court_playing'] = dict(st(), src=ev('RV.tape.audio.currentSrc'), t=ev('RV.tape.audio.currentTime'))
    pg.screenshot(path=f'{OUT}/04_court_in_deck.png')
    real(3000); res['checks']['court_advancing'] = dict(st(), t=ev('RV.tape.audio.currentTime'), dur=ev('RV.tape.audio.duration'))
    pg.mouse.click(P_pod['x'], P_pod['y']); real(900); res['checks']['swap_to_podcast'] = dict(st(), courtPos=ev('RV.tape.TAPES[2].pos'))
    W(1500); res['checks']['court_home_after_swap'] = ev('+RV.tape.TAPES[2].cs.position.distanceTo(RV.tape.TAPES[2].HOME_P).toFixed(4)')
    pg.screenshot(path=f'{OUT}/05_court_back_on_top.png')
    # back to the court case: resumes where it was
    pg.mouse.click(P_box['x'], P_box['y']); real(3000); res['checks']['podcast_in_deck'] = dict(st(), src=ev('RV.tape.audio.currentSrc'))
    P_ct = at('RV.tape.TAPES[2].cs')
    pg.mouse.click(P_ct['x'], P_ct['y']); real(900); res['checks']['click_court_again'] = st()
    W(1500); res['checks']['podcast_home'] = ev('+RV.tape.TAPES[1].cs.position.distanceTo(RV.tape.TAPES[1].HOME_P).toFixed(4)')
    pg.mouse.click(P_box['x'], P_box['y']); real(2500); res['checks']['court_resumed'] = dict(st(), src=ev('RV.tape.audio.currentSrc'), t=ev('RV.tape.audio.currentTime'))
    ev('RV.tape.press("pause")'); real(600); res['checks']['pause_button'] = dict(st(), paused=ev('RV.tape.audio.paused'))
    ev('RV.tape.press("eject")'); real(800)
    r = ev('''(() => { const c = RV.camera.getWorldPosition(new THREE.Vector3()), t = RV.tape.TAPES[1].cs.getWorldPosition(new THREE.Vector3()); const d = t.sub(c).normalize(); const ctl = new THREE.Object3D(); RV.scene.add(ctl); window.__ctl = ctl;
        return { handled: RV.media.selectStart(ctl, c, d) }; })()'''); real(900)
    res['checks']['vr_select_podcast'] = dict(r, **st())
    W(1500); res['checks']['court_home_after_vr_grab'] = ev('+RV.tape.TAPES[2].cs.position.distanceTo(RV.tape.TAPES[2].HOME_P).toFixed(4)')
    res['checks']['labels'] = ev('RV.tape.TAPES.map(T => T.label.titleA)')
    b.close()
print(json.dumps(res, indent=1))
