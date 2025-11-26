import React, { useRef, useState, useEffect } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, PerspectiveCamera, Environment } from '@react-three/drei';
import { OBJLoader } from 'three/examples/jsm/loaders/OBJLoader';
import * as THREE from 'three';

// Real 3D Model Loader
function RealMeshModel({ meshPath }) {
  const meshRef = useRef();
  const [hovered, setHovered] = useState(false);
  const [model, setModel] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Strip absolute path prefix if present
    let relativePath = meshPath;
    if (meshPath.includes('/Mesh/')) {
      relativePath = meshPath.split('/Mesh/')[1];
    }
    
    const objPath = relativePath.replace('.off', '.obj').replace('.OFF', '.obj');
    const apiUrl = `http://localhost:5001/api/mesh/${objPath}`;
    
    console.log('Loading mesh from:', apiUrl);
    
    const loader = new OBJLoader();
    
    loader.load(
      apiUrl,
      (obj) => {
        const box = new THREE.Box3().setFromObject(obj);
        const center = box.getCenter(new THREE.Vector3());
        const size = box.getSize(new THREE.Vector3());
        const maxDim = Math.max(size.x, size.y, size.z);
        const scale = 2 / maxDim;
        
        obj.scale.multiplyScalar(scale);
        obj.position.sub(center.multiplyScalar(scale));
        
        setModel(obj);
        setLoading(false);
      },
      undefined,
      (err) => {
        console.error('Error loading mesh:', err);
        setLoading(false);
      }
    );
  }, [meshPath]);

  useFrame((state) => {
    if (meshRef.current && model) {
      meshRef.current.rotation.y += 0.005;
      meshRef.current.position.y = Math.sin(state.clock.elapsedTime * 1.2) * 0.1;
      
      const targetScale = hovered ? 1.08 : 1;
      meshRef.current.scale.lerp(
        new THREE.Vector3(targetScale, targetScale, targetScale),
        0.1
      );
    }
  });

  if (loading || !model) {
    return (
      <mesh>
        <boxGeometry args={[0.5, 0.5, 0.5]} />
        <meshStandardMaterial color="#667eea" wireframe />
      </mesh>
    );
  }

  return (
    <group
      ref={meshRef}
      onPointerOver={() => setHovered(true)}
      onPointerOut={() => setHovered(false)}
    >
      <primitive object={model}>
        <meshStandardMaterial
          color={hovered ? "#B565D8" : "#8B9DC3"}
          roughness={0.4}
          metalness={0.6}
        />
      </primitive>
    </group>
  );
}

function MeshViewer3D({ meshPath, meshName }) {
  return (
    <Canvas
      style={{
        width: '100%',
        height: '400px',
        background: 'radial-gradient(ellipse at center, #1a1f3a 0%, #0f1729 100%)',
      }}
    >
      <PerspectiveCamera makeDefault position={[0, 0, 4.5]} />
      
      <ambientLight intensity={0.4} />
      <spotLight position={[10, 10, 10]} angle={0.3} penumbra={1} intensity={1} />
      <pointLight position={[-5, -5, -5]} intensity={0.3} color="#9D50BB" />
      
      <Environment preset="city" />
      
      <RealMeshModel meshPath={meshPath} />
      
      <OrbitControls
        enableZoom={true}
        enablePan={false}
        enableRotate={true}
        maxDistance={8}
        minDistance={2}
        enableDamping
        dampingFactor={0.05}
      />
    </Canvas>
  );
}

export default MeshViewer3D;
