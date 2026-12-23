import * as THREE from 'three/webgpu';
const r = new THREE.WebGPURenderer({ antialias: true, trackTimestamp: true }); await r.init(); r.setSize(innerWidth, innerHeight); document.body.append(r.domElement);
const s = new THREE.Scene(), c = new THREE.PerspectiveCamera(50, innerWidth / innerHeight); c.position.z = 3; s.add(new THREE.Mesh(new THREE.BoxGeometry(), new THREE.MeshNormalMaterial()));
r.setAnimationLoop(() => { s.children[0].rotation.y += 0.01; r.render(s, c); });
(window as any).__ready = true; (window as any).info = () => ({ webgpu: (r.backend as any).isWebGPUBackend, gpu: (r.backend as any).device?.adapterInfo?.vendor });
