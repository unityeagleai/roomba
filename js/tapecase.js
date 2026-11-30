// The cassette case of 'The People v. Roomba King' (Nov 30, Unity: 'make the cassette case laying around in the shelf').
// A closed clear plastic case with the tape's J-card in it (front panel under the lid, the yellow spine on its left edge),
// lying casually on the board at 0.82 behind the little tape row left of the silver boombox, cover up and turned a bit,
// the top of the cover towards the wall so it reads the right way up from the room. The tape itself still lies on top of
// the boombox and plays as before (tape.js). The case is only to look at: it is not picked up, and it sits behind the
// two cassettes, so it never gets in the way of grabbing them.
// Textures: tools/make_tape_case.py (from the J-card art).
(function () {
'use strict';
const RV = window.RV, THREE = window.THREE;
if (!RV || !RV.scene) return;
const scene = RV.scene, renderer = RV.renderer;
const CW = 0.069, CL = 0.109, CT = 0.017;          // a real cassette case: 69 x 109 x 17 mm
const BY = 0.8325;                                   // top of the board the boombox stands on
const POS = new THREE.Vector3(1.865, BY + CT / 2 + 0.0008, -2.092), YAW = 0.22;
const loader = new THREE.TextureLoader();
function tex(url) { const t = loader.load(url); t.encoding = THREE.sRGBEncoding; t.anisotropy = (renderer && renderer.capabilities.getMaxAnisotropy()) || 4; return t; }
const frontT = tex('assets/img/case_court_front.jpg?v=20261130'), spineT = tex('assets/img/case_court_spine.jpg?v=20261130');
spineT.center.set(0.5, 0.5);
const plastic = new THREE.MeshPhongMaterial({ color: 0x3a3c44, specular: 0x888c96, shininess: 90 });
const back = new THREE.MeshPhongMaterial({ color: 0x1c1c22, specular: 0x444448, shininess: 50 });
const front = new THREE.MeshPhongMaterial({ map: frontT, specular: 0x2c2e34, shininess: 70 });
const spine = new THREE.MeshPhongMaterial({ map: spineT, specular: 0x50545c, shininess: 70 });
const g = new THREE.Group(); g.name = 'people v roomba king case'; g.position.copy(POS); g.rotation.y = YAW; scene.add(g);
// lying flat: x across the cover, y up through it, -z towards the top of the cover. Faces: +x, -x, +y, -y, +z, -z.
const box = new THREE.Mesh(new THREE.BoxGeometry(CW, CT, CL), [plastic, spine, front, back, plastic, plastic]); box.name = 'tape case'; g.add(box);
// a glossy sheet of plastic just over the cover: catches the light like the lid of a real case
const gloss = new THREE.Mesh(new THREE.PlaneGeometry(CW - 0.001, CL - 0.001), new THREE.MeshPhongMaterial({ color: 0xffffff, transparent: true, opacity: 0.04, depthWrite: false, specular: 0xffffff, shininess: 140 }));
gloss.rotation.x = -Math.PI / 2; gloss.position.y = CT / 2 + 0.0006; gloss.renderOrder = 2; g.add(gloss);
RV.tapeCase = { group: g, spineTex: spineT, _debug: () => ({ pos: g.position.toArray().map(v => +v.toFixed(4)), yaw: g.rotation.y, loaded: !!(frontT.image && spineT.image) }) };
})();
