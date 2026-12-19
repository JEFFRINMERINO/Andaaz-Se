import { useEffect, useMemo, useRef } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { Environment, Lightformer } from "@react-three/drei";
import * as THREE from "three";

function seeded(index, offset = 0) {
  const x = Math.sin((index + 1) * 12.9898 + offset * 78.233) * 43758.5453;
  return x - Math.floor(x);
}

function createHammeredBumpTexture() {
  const size = 256;
  const canvas = document.createElement("canvas");
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;

  ctx.fillStyle = "#808080";
  ctx.fillRect(0, 0, size, size);

  for (let i = 0; i < 420; i += 1) {
    const x = seeded(i, 1) * size;
    const y = seeded(i, 2) * size;
    const r = 4 + seeded(i, 3) * 8;
    const shade = Math.floor(105 + seeded(i, 4) * 52);
    const grad = ctx.createRadialGradient(x, y, 0, x, y, r);
    grad.addColorStop(0, `rgb(${shade},${shade},${shade})`);
    grad.addColorStop(1, "rgba(128,128,128,0)");
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(3, 2);
  tex.needsUpdate = true;
  return tex;
}

function createSteamTexture() {
  const size = 128;
  const canvas = document.createElement("canvas");
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;

  const grad = ctx.createRadialGradient(
    size / 2,
    size / 2,
    4,
    size / 2,
    size / 2,
    size / 2
  );
  grad.addColorStop(0, "rgba(255, 248, 236, 0.85)");
  grad.addColorStop(0.45, "rgba(252, 236, 214, 0.42)");
  grad.addColorStop(1, "rgba(252, 236, 214, 0)");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, size, size);

  const tex = new THREE.CanvasTexture(canvas);
  tex.needsUpdate = true;
  return tex;
}

function SimmeringCurry({ curryY, isMobile, reducedMotion }) {
  const meshRef = useRef(null);
  const baseGeo = useMemo(() => {
    const geo = new THREE.CircleGeometry(0.84, isMobile ? 28 : 44);
    geo.rotateX(-Math.PI / 2);
    const pos = geo.attributes.position;
    geo.userData.basePositions = Float32Array.from(pos.array);
    return geo;
  }, [isMobile]);

  useEffect(() => () => baseGeo.dispose(), [baseGeo]);

  useFrame(({ clock }) => {
    if (!meshRef.current || reducedMotion) return;
    const t = clock.getElapsedTime();
    const pos = meshRef.current.geometry.attributes.position;
    const base = meshRef.current.geometry.userData.basePositions;
    if (!base) return;

    for (let i = 0; i < pos.count; i += 1) {
      const ix = i * 3;
      const bx = base[ix];
      const bz = base[ix + 2];
      const dist = Math.sqrt(bx * bx + bz * bz);
      const wave =
        Math.sin(dist * 9.5 - t * 3.1) * 0.015 +
        Math.cos(bx * 5.2 + t * 2.2) * 0.008;
      const edgeFade = Math.max(0, 1 - (dist / 0.84) ** 2);
      pos.setY(i, wave * edgeFade);
    }
    pos.needsUpdate = true;
    meshRef.current.geometry.computeVertexNormals();
  });

  return (
    <mesh ref={meshRef} geometry={baseGeo} position={[0, curryY, 0]} receiveShadow>
      <meshStandardMaterial
        color="#c64e15"
        emissive="#4a1604"
        emissiveIntensity={0.35}
        roughness={0.22}
        metalness={0.08}
      />
    </mesh>
  );
}

function CurryBubbles({ curryY, isMobile, reducedMotion }) {
  const count = isMobile ? 14 : 26;
  const instRef = useRef(null);
  const dummy = useMemo(() => new THREE.Object3D(), []);

  const bubbles = useMemo(
    () =>
      Array.from({ length: count }).map((_, i) => {
        const angle = seeded(i, 11) * Math.PI * 2;
        const radius = Math.sqrt(seeded(i, 12)) * 0.68;
        return {
          x: Math.cos(angle) * radius,
          z: Math.sin(angle) * radius,
          speed: 0.45 + seeded(i, 13) * 0.55,
          phase: seeded(i, 14),
          maxSize: 0.02 + seeded(i, 15) * 0.026,
        };
      }),
    [count]
  );

  useFrame(({ clock }) => {
    if (!instRef.current) return;
    const t = clock.getElapsedTime();
    for (let i = 0; i < count; i += 1) {
      const b = bubbles[i];
      const life = reducedMotion ? b.phase : (t * b.speed + b.phase) % 1;
      const scale =
        life < 0.75
          ? b.maxSize * (0.4 + life * 0.9)
          : b.maxSize * Math.max(0.01, (1 - life) * 4.2);
      const yOffset = curryY + 0.004 + life * 0.025;
      dummy.position.set(b.x, yOffset, b.z);
      dummy.scale.set(scale, scale * 0.75, scale);
      dummy.updateMatrix();
      instRef.current.setMatrixAt(i, dummy.matrix);
    }
    instRef.current.instanceMatrix.needsUpdate = true;
  });

  return (
    <instancedMesh ref={instRef} args={[undefined, undefined, count]}>
      <sphereGeometry args={[1, 12, 10]} />
      <meshStandardMaterial
        color="#ef8a32"
        emissive="#7a2c08"
        emissiveIntensity={0.45}
        roughness={0.14}
        metalness={0.05}
      />
    </instancedMesh>
  );
}

function WoodenLadle({ curryY, reducedMotion }) {
  const ladleRef = useRef(null);

  const handleGeo = useMemo(() => {
    const pts = [
      new THREE.Vector2(0.018, 0),
      new THREE.Vector2(0.024, 0.35),
      new THREE.Vector2(0.022, 1.05),
      new THREE.Vector2(0.032, 1.48),
      new THREE.Vector2(0.018, 1.56),
      new THREE.Vector2(0.0, 1.57),
    ];
    return new THREE.LatheGeometry(pts, 18);
  }, []);

  useEffect(() => () => handleGeo.dispose(), [handleGeo]);

  useFrame(({ clock }) => {
    if (!ladleRef.current || reducedMotion) return;
    const t = clock.getElapsedTime();
    const orbit = t * 0.78;
    ladleRef.current.position.x = Math.cos(orbit) * 0.16;
    ladleRef.current.position.z = Math.sin(orbit) * 0.14;
    ladleRef.current.position.y = curryY + 0.02 + Math.sin(t * 1.56) * 0.015;
    ladleRef.current.rotation.y = -orbit + 0.45;
    ladleRef.current.rotation.z = -0.34 + Math.sin(t * 1.5) * 0.05;
    ladleRef.current.rotation.x = 0.22 + Math.cos(t * 1.2) * 0.04;
  });

  return (
    <group
      ref={ladleRef}
      position={[0.14, curryY + 0.02, 0.04]}
      rotation={[0.22, 0.45, -0.34]}
    >
      {/* Carved wooden ladle bowl submerged slightly in curry */}
      <mesh position={[0, -0.02, 0]} scale={[1.15, 0.52, 1.15]} castShadow>
        <sphereGeometry args={[0.16, 20, 16, 0, Math.PI * 2, Math.PI * 0.45, Math.PI * 0.55]} />
        <meshStandardMaterial color="#5c3317" roughness={0.62} metalness={0.05} />
      </mesh>
      {/* Dark teak handle */}
      <mesh geometry={handleGeo} position={[0, 0.0, 0]} castShadow>
        <meshStandardMaterial color="#6e3e1c" roughness={0.55} metalness={0.04} />
      </mesh>
    </group>
  );
}

function RisingSteam({ curryY, isMobile, reducedMotion }) {
  const count = isMobile ? 12 : 22;
  const groupRef = useRef(null);
  const steamTex = useMemo(() => createSteamTexture(), []);

  useEffect(() => () => steamTex?.dispose(), [steamTex]);

  const particles = useMemo(
    () =>
      Array.from({ length: count }).map((_, i) => ({
        startX: (seeded(i, 21) - 0.5) * 0.72,
        startZ: (seeded(i, 22) - 0.5) * 0.72,
        speed: 0.16 + seeded(i, 23) * 0.14,
        phase: seeded(i, 24),
        driftAmp: 0.09 + seeded(i, 25) * 0.12,
        driftFreq: 0.8 + seeded(i, 26) * 0.7,
        baseSize: 0.36 + seeded(i, 27) * 0.28,
      })),
    [count]
  );

  useFrame(({ clock, camera }) => {
    if (!groupRef.current) return;
    const t = clock.getElapsedTime();
    const children = groupRef.current.children;
    for (let i = 0; i < children.length; i += 1) {
      const sprite = children[i];
      const p = particles[i];
      if (!sprite || !p) continue;
      const progress = reducedMotion ? p.phase : (t * p.speed + p.phase) % 1;
      const y = curryY + 0.12 + progress * 1.95;
      const swayX = Math.sin(t * p.driftFreq + p.phase * 6.28) * p.driftAmp * progress;
      const swayZ = Math.cos(t * p.driftFreq * 0.8 + p.phase * 6.28) * p.driftAmp * 0.6 * progress;

      sprite.position.set(p.startX + swayX, y, p.startZ + swayZ);
      const scale = p.baseSize * (0.55 + progress * 1.35);
      sprite.scale.set(scale, scale, scale);
      sprite.quaternion.copy(camera.quaternion);
      const alpha = reducedMotion
        ? 0.18
        : Math.sin(progress * Math.PI) * 0.28 * (1 - progress * 0.45);
      if (sprite.material) {
        sprite.material.opacity = Math.max(0, alpha);
      }
    }
  });

  if (!steamTex) return null;

  return (
    <group ref={groupRef}>
      {particles.map((p, idx) => (
        <mesh key={idx} position={[p.startX, curryY + 0.3, p.startZ]}>
          <planeGeometry args={[1, 1]} />
          <meshBasicMaterial
            map={steamTex}
            transparent
            depthWrite={false}
            opacity={0.22}
            blending={THREE.NormalBlending}
          />
        </mesh>
      ))}
    </group>
  );
}

function FloatingSpices({ isMobile, reducedMotion }) {
  const spicesGroupRef = useRef(null);

  const chiliGeo = useMemo(() => {
    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(0, 0, 0),
      new THREE.Vector3(0.06, 0.08, 0.01),
      new THREE.Vector3(0.08, 0.18, -0.02),
      new THREE.Vector3(0.02, 0.26, -0.03),
    ]);
    return new THREE.TubeGeometry(curve, 16, 0.024, 8, false);
  }, []);

  useEffect(() => () => chiliGeo.dispose(), [chiliGeo]);

  useFrame(({ clock }) => {
    if (!spicesGroupRef.current || reducedMotion) return;
    const t = clock.getElapsedTime();
    const children = spicesGroupRef.current.children;
    for (let i = 0; i < children.length; i += 1) {
      const item = children[i];
      const base = item.userData.basePos;
      if (!base) continue;
      item.position.y = base[1] + Math.sin(t * 1.15 + i * 1.4) * 0.06;
      item.rotation.z = Math.sin(t * 0.75 + i) * 0.12;
      item.rotation.y += 0.003;
    }
  });

  const spiceNodes = useMemo(
    () => [
      { id: "chili-1", kind: "chili", pos: [-1.45, 0.36, 0.32], rot: [0.3, 0.4, 0.5] },
      { id: "chili-2", kind: "chili", pos: [1.38, 0.54, -0.18], rot: [-0.4, -0.3, -0.6] },
      { id: "cardamom-1", kind: "cardamom", pos: [-1.28, 0.88, -0.25], rot: [0.4, 0.2, 0.7] },
      { id: "cardamom-2", kind: "cardamom", pos: [1.22, -0.18, 0.66], rot: [0.2, 0.9, 0.3] },
      { id: "cinnamon-1", kind: "cinnamon", pos: [1.5, 0.1, 0.22], rot: [0.5, 0.3, 0.8] },
      { id: "leaf-1", kind: "leaf", pos: [-1.18, -0.12, 0.76], rot: [0.4, -0.3, 0.5] },
      { id: "leaf-2", kind: "leaf", pos: [1.08, 0.95, 0.18], rot: [-0.3, 0.4, -0.5] },
      ...(isMobile
        ? []
        : [
            { id: "anise-1", kind: "anise", pos: [-1.52, 0.64, -0.52], rot: [0.6, 0.2, 0.2] },
            { id: "cardamom-3", kind: "cardamom", pos: [1.46, 0.78, -0.54], rot: [0.1, 0.7, 0.4] },
          ]),
    ],
    [isMobile]
  );

  return (
    <group ref={spicesGroupRef}>
      {spiceNodes.map((node) => (
        <group
          key={node.id}
          position={node.pos}
          rotation={node.rot}
          userData={{ basePos: node.pos }}
        >
          {node.kind === "chili" && (
            <group>
              <mesh geometry={chiliGeo} castShadow>
                <meshStandardMaterial color="#b92418" roughness={0.34} metalness={0.08} />
              </mesh>
              <mesh position={[0, -0.025, 0]} rotation={[0.2, 0, 0.1]}>
                <cylinderGeometry args={[0.008, 0.012, 0.055, 8]} />
                <meshStandardMaterial color="#4b6b2b" roughness={0.65} />
              </mesh>
            </group>
          )}
          {node.kind === "cardamom" && (
            <mesh scale={[0.055, 0.085, 0.05]}>
              <sphereGeometry args={[1, 14, 12]} />
              <meshStandardMaterial color="#7b964c" roughness={0.62} />
            </mesh>
          )}
          {node.kind === "cinnamon" && (
            <mesh>
              <cylinderGeometry args={[0.032, 0.036, 0.26, 12, 1, true]} />
              <meshStandardMaterial
                color="#7e4828"
                roughness={0.78}
                side={THREE.DoubleSide}
              />
            </mesh>
          )}
          {node.kind === "leaf" && (
            <mesh scale={[0.08, 0.012, 0.14]}>
              <sphereGeometry args={[1, 12, 8]} />
              <meshStandardMaterial color="#3c7335" roughness={0.48} />
            </mesh>
          )}
          {node.kind === "anise" && (
            <group>
              {[0, 1, 2, 3, 4, 5, 6, 7].map((petal) => (
                <mesh
                  key={petal}
                  rotation={[0, (petal * Math.PI) / 4, 0]}
                  position={[0, 0, 0]}
                >
                  <boxGeometry args={[0.03, 0.018, 0.12]} />
                  <meshStandardMaterial color="#582c1a" roughness={0.7} />
                </mesh>
              ))}
            </group>
          )}
        </group>
      ))}
    </group>
  );
}

function BrassHandiAssembly({
  isMobile,
  reducedMotion,
  pointerRef,
  dragSpinRef,
  autoRotate,
  hovered,
}) {
  const sceneRootRef = useRef(null);
  const potGroupRef = useRef(null);
  const emberLightRef = useRef(null);

  const hammeredBump = useMemo(() => createHammeredBumpTexture(), []);
  useEffect(() => () => hammeredBump?.dispose(), [hammeredBump]);

  const handiOuterGeo = useMemo(() => {
    const profile = [
      new THREE.Vector2(0.0, -0.78),
      new THREE.Vector2(0.54, -0.77),
      new THREE.Vector2(0.84, -0.66),
      new THREE.Vector2(1.09, -0.36),
      new THREE.Vector2(1.16, -0.02),
      new THREE.Vector2(1.04, 0.24),
      new THREE.Vector2(0.88, 0.42),
      new THREE.Vector2(0.95, 0.5),
      new THREE.Vector2(1.02, 0.53),
      new THREE.Vector2(0.98, 0.56),
      new THREE.Vector2(0.88, 0.5),
    ];
    return new THREE.LatheGeometry(profile, isMobile ? 32 : 52);
  }, [isMobile]);

  const handiInnerGeo = useMemo(() => {
    const profile = [
      new THREE.Vector2(0.87, 0.49),
      new THREE.Vector2(0.85, 0.34),
      new THREE.Vector2(0.94, 0.1),
      new THREE.Vector2(0.76, -0.45),
      new THREE.Vector2(0.0, -0.58),
    ];
    return new THREE.LatheGeometry(profile, isMobile ? 28 : 44);
  }, [isMobile]);

  useEffect(() => {
    return () => {
      handiOuterGeo.dispose();
      handiInnerGeo.dispose();
    };
  }, [handiOuterGeo, handiInnerGeo]);

  useFrame(({ clock }, delta) => {
    const t = clock.getElapsedTime();
    if (sceneRootRef.current) {
      const targetRotY = (pointerRef.current.x || 0) * 0.24 + (dragSpinRef.current || 0);
      const targetRotX = 0.08 + (pointerRef.current.y || 0) * 0.12;
      sceneRootRef.current.rotation.y = THREE.MathUtils.lerp(
        sceneRootRef.current.rotation.y,
        targetRotY,
        Math.min(1, delta * 5.2)
      );
      sceneRootRef.current.rotation.x = THREE.MathUtils.lerp(
        sceneRootRef.current.rotation.x,
        targetRotX,
        Math.min(1, delta * 5.2)
      );
      const targetScale = hovered ? 1.03 : 1;
      const curScale = sceneRootRef.current.scale.x;
      const nextScale = THREE.MathUtils.lerp(curScale, targetScale, Math.min(1, delta * 4));
      sceneRootRef.current.scale.setScalar(nextScale);
    }

    if (potGroupRef.current && !reducedMotion) {
      if (autoRotate) {
        potGroupRef.current.rotation.y += delta * 0.36;
      } else {
        potGroupRef.current.rotation.y = Math.sin(t * 0.35) * 0.16;
      }
      potGroupRef.current.position.y = Math.sin(t * 1.1) * 0.014;
    }

    if (emberLightRef.current && !reducedMotion) {
      emberLightRef.current.intensity = 1.65 + Math.sin(t * 2.8) * 0.32;
    }
  });

  const curryY = 0.24;

  return (
    <group ref={sceneRootRef} position={[0, -0.05, 0]}>
      {/* Warm under-hearth glow & dark chulha trivet */}
      <pointLight
        ref={emberLightRef}
        position={[0, -0.82, 0.2]}
        color="#ff5a1f"
        intensity={1.7}
        distance={4.2}
      />

      {/* Glowing embers core */}
      <mesh position={[0, -0.98, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[0.72, 24]} />
        <meshStandardMaterial
          color="#6b1f09"
          emissive="#e04b12"
          emissiveIntensity={1.45}
          roughness={0.85}
        />
      </mesh>

      {/* Wrought iron chulha ring */}
      <mesh position={[0, -0.82, 0]} rotation={[Math.PI / 2, 0, 0]} receiveShadow castShadow>
        <torusGeometry args={[0.74, 0.055, 14, 36]} />
        <meshStandardMaterial color="#211815" roughness={0.72} metalness={0.55} />
      </mesh>

      {/* Countertop stone base */}
      <mesh position={[0, -1.04, 0]} receiveShadow>
        <cylinderGeometry args={[1.62, 1.68, 0.1, 40]} />
        <meshStandardMaterial color="#1f130d" roughness={0.86} metalness={0.12} />
      </mesh>

      {/* Centerpiece Hammered Brass Handi + Curry + Steam + Ladle */}
      <group ref={potGroupRef}>
        <mesh geometry={handiOuterGeo} castShadow receiveShadow>
          <meshStandardMaterial
            color="#d79b3c"
            roughness={0.26}
            metalness={0.86}
            bumpMap={hammeredBump}
            bumpScale={0.014}
          />
        </mesh>

        {/* Inner seasoned bronze vessel wall */}
        <mesh geometry={handiInnerGeo}>
          <meshStandardMaterial
            color="#4a2815"
            roughness={0.52}
            metalness={0.35}
            side={THREE.BackSide}
          />
        </mesh>

        {/* Decorative copper shoulder band */}
        <mesh position={[0, 0.24, 0]} rotation={[Math.PI / 2, 0, 0]}>
          <torusGeometry args={[1.03, 0.024, 12, 40]} />
          <meshStandardMaterial color="#b95628" roughness={0.28} metalness={0.82} />
        </mesh>

        {/* Dual forged brass side handles */}
        <mesh position={[-1.13, 0.06, 0]} rotation={[0, Math.PI / 2, 0]} castShadow>
          <torusGeometry args={[0.15, 0.026, 10, 20, Math.PI]} />
          <meshStandardMaterial color="#b86026" roughness={0.3} metalness={0.84} />
        </mesh>
        <mesh position={[1.13, 0.06, 0]} rotation={[0, -Math.PI / 2, 0]} castShadow>
          <torusGeometry args={[0.15, 0.026, 10, 20, Math.PI]} />
          <meshStandardMaterial color="#b86026" roughness={0.3} metalness={0.84} />
        </mesh>

        <SimmeringCurry curryY={curryY} isMobile={isMobile} reducedMotion={reducedMotion} />
        <CurryBubbles curryY={curryY} isMobile={isMobile} reducedMotion={reducedMotion} />
        <WoodenLadle curryY={curryY} reducedMotion={reducedMotion} />
        <RisingSteam curryY={curryY} isMobile={isMobile} reducedMotion={reducedMotion} />
      </group>

      {/* Ambient floating Indian spices */}
      <FloatingSpices isMobile={isMobile} reducedMotion={reducedMotion} />
    </group>
  );
}

export default function HeroPotCanvas({
  isMobile,
  reducedMotion,
  autoRotate,
  pointerRef,
  dragSpinRef,
  hovered,
  onWebGLError,
}) {
  return (
    <Canvas
      shadows={!isMobile}
      dpr={isMobile ? [1, 1.5] : [1, 2]}
      camera={{ position: [0.15, 1.65, 3.85], fov: isMobile ? 42 : 36 }}
      gl={{
        antialias: true,
        alpha: true,
        powerPreference: isMobile ? "low-power" : "high-performance",
        toneMapping: THREE.ACESFilmicToneMapping,
        toneMappingExposure: 1.08,
      }}
      onCreated={({ gl }) => {
        gl.domElement.addEventListener("webglcontextlost", (e) => {
          e.preventDefault();
          onWebGLError?.();
        });
      }}
    >
      <ambientLight intensity={0.48} color="#f5dec0" />
      <directionalLight
        position={[3.6, 5.2, 3.8]}
        intensity={2.45}
        color="#ffe5be"
        castShadow={!isMobile}
        shadow-mapSize-width={1024}
        shadow-mapSize-height={1024}
      />
      <pointLight position={[-3.2, 1.8, 2.2]} intensity={1.7} color="#e06b38" />
      <pointLight position={[2.2, 2.4, -2.8]} intensity={1.25} color="#f4b56a" />

      {/* Offline procedural studio reflection rig (zero remote HDR fetches) */}
      <Environment resolution={128}>
        <Lightformer
          form="rect"
          intensity={2.4}
          color="#fff1d8"
          position={[3, 4, 3]}
          scale={[5, 3, 1]}
          target={[0, 0, 0]}
        />
        <Lightformer
          form="ring"
          intensity={1.5}
          color="#eb8f46"
          position={[-3, 2, -2]}
          scale={[4, 4, 1]}
          target={[0, 0, 0]}
        />
        <Lightformer
          form="circle"
          intensity={1.1}
          color="#a83b1d"
          position={[0, -2, 2]}
          scale={[4, 4, 1]}
          target={[0, 0, 0]}
        />
      </Environment>

      <BrassHandiAssembly
        isMobile={isMobile}
        reducedMotion={reducedMotion}
        pointerRef={pointerRef}
        dragSpinRef={dragSpinRef}
        autoRotate={autoRotate}
        hovered={hovered}
      />
    </Canvas>
  );
}
