// import React from 'react';
// import { Button, Space } from 'antd';

// const ViewerSection = ({
//   cubeCanvasRef,
//   handleCubeClick,
//   cameraRef,
//   controlsRef,
// }) => {
//   return (
//     <div style={{
//       position: 'absolute',
//       top: 0,
//       left: 0,
//       right: 0,
//       bottom: 0,
//       border: '2px solid #059669',
//       borderRadius: '12px',
//       pointerEvents: 'none',
//       boxShadow: 'inset 0 0 0 1px rgba(5, 150, 105, 0.1)'
//     }}>
//       <div className="nav-cube-container" style={{
//         border: '1.5px solid #059669',
//         borderRadius: '8px',
//         pointerEvents: 'auto',
//         boxShadow: '0 2px 8px rgba(5, 150, 105, 0.15)'
//       }}>
//         <canvas ref={cubeCanvasRef} className="nav-cube-canvas" />
//         <div className="nav-cube-overlay">
//           <div onClick={() => handleCubeClick('top')} style={{ gridColumn: 2, gridRow: 1 }} />
//           <div onClick={() => handleCubeClick('left')} style={{ gridColumn: 1, gridRow: 2 }} />
//           <div onClick={() => handleCubeClick('front')} style={{ gridColumn: 2, gridRow: 2 }} />
//           <div onClick={() => handleCubeClick('right')} style={{ gridColumn: 3, gridRow: 2 }} />
//           <div onClick={() => handleCubeClick('bottom')} style={{ gridColumn: 2, gridRow: 3 }} />
//         </div>
//       </div>

//       <div style={{
//         position: 'absolute',
//         bottom: 16,
//         left: '50%',
//         transform: 'translateX(-50%)',
//         zIndex: 100,
//         pointerEvents: 'auto'
//       }}>
//         <Space>
//           <Button 
//             onClick={() => handleCubeClick('front')}
//             style={{
//               background: 'rgba(255, 255, 255, 0.98)',
//               backdropFilter: 'blur(10px)',
//               border: '1.5px solid #059669',
//               borderRadius: 12,
//               padding: '10px 20px',
//               height: 'auto',
//               fontWeight: 600,
//               boxShadow: '0 2px 12px rgba(5, 150, 105, 0.12)',
//               transition: 'all 0.2s ease'
//             }}
//           >
//             Front
//           </Button>
//           <Button 
//             onClick={() => handleCubeClick('top')}
//             style={{
//               background: 'rgba(255, 255, 255, 0.98)',
//               backdropFilter: 'blur(10px)',
//               border: '1.5px solid #059669',
//               borderRadius: 12,
//               padding: '10px 20px',
//               height: 'auto',
//               fontWeight: 600,
//               boxShadow: '0 2px 12px rgba(5, 150, 105, 0.12)',
//               transition: 'all 0.2s ease'
//             }}
//           >
//             Top
//           </Button>
//           <Button 
//             onClick={() => handleCubeClick('right')}
//             style={{
//               background: 'rgba(255, 255, 255, 0.95)',
//               backdropFilter: 'blur(10px)',
//               border: '2px solid #059669',
//               borderRadius: 10,
//               padding: '12px 18px',
//               height: 'auto',
//               fontWeight: 700,
//               boxShadow: '0 4px 16px rgba(0, 0, 0, 0.08)'
//             }}
//           >
//             Right
//           </Button>
//           <Button 
//             onClick={() => {
//               if (cameraRef.current) {
//                 cameraRef.current.position.set(6, 6, 6);
//                 cameraRef.current.lookAt(0, 0, 0);
//                 controlsRef.current?.update();
//               }
//             }}
//             style={{
//               background: 'rgba(255, 255, 255, 0.95)',
//               backdropFilter: 'blur(10px)',
//               border: '2px solid #059669',
//               borderRadius: 10,
//               padding: '12px 18px',
//               height: 'auto',
//               fontWeight: 700,
//               boxShadow: '0 4px 16px rgba(0, 0, 0, 0.08)'
//             }}
//           >
//             Isometric
//           </Button>
//         </Space>
//       </div>
//     </div>
//   );
// };

// export default ViewerSection;
import React, { useRef } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Text } from '@react-three/drei';
import * as THREE from 'three';
import { HomeOutlined } from '@ant-design/icons';
import { ArrowDown, ArrowLeft, ArrowRight, ArrowUp, Box, ChevronDown, Hand, LayoutGrid, Orbit, PanelsTopLeft, RotateCw } from 'lucide-react';
import { Popover } from 'antd';
import './ViewerSection.css';

const ORTHOGRAPHIC_VIEWS = [
  { key: 'top', label: 'Top' },
  { key: 'bottom', label: 'Bottom' },
  { key: 'left', label: 'Left' },
  { key: 'right', label: 'Right' },
  { key: 'front', label: 'Front' },
  { key: 'back', label: 'Back' },
];

const ISOMETRIC_VIEWS = [
  { key: 'sw', label: 'SW' },
  { key: 'se', label: 'SE' },
  { key: 'nw', label: 'NW' },
  { key: 'ne', label: 'NE' },
];

const VIEWPORT_LAYOUTS = [
  { key: 'single', label: 'Single' },
  { key: 'two-vertical', label: 'Two: Vertical' },
  { key: 'four-equal', label: 'Four: Equal' },
  { key: 'four-right', label: 'Four: Right' },
];

const VIEWPORT_GUIDES = {
  'two-vertical': [
    { left: '0%', top: '0%', width: '50%', height: '100%', label: 'Front' },
    { left: '50%', top: '0%', width: '50%', height: '100%', label: 'Isometric' },
  ],
  'four-equal': [
    { left: '0%', top: '0%', width: '50%', height: '50%', label: 'Top' },
    { left: '50%', top: '0%', width: '50%', height: '50%', label: 'Front' },
    { left: '0%', top: '50%', width: '50%', height: '50%', label: 'Left' },
    { left: '50%', top: '50%', width: '50%', height: '50%', label: 'Isometric' },
  ],
  'four-right': [
    { left: '0%', top: '0%', width: '67%', height: '100%', label: 'Isometric' },
    { left: '67%', top: '0%', width: '33%', height: '33.33%', label: 'Top' },
    { left: '67%', top: '33.33%', width: '33%', height: '33.34%', label: 'Front' },
    { left: '67%', top: '66.67%', width: '33%', height: '33.33%', label: 'Right' },
  ],
};

const ViewControlPopover = ({ label, icon: Icon, children }) => (
  <Popover
    trigger={['hover', 'click']}
    placement="topRight"
    mouseEnterDelay={0.15}
    content={<div className="view-control-popover">{children}</div>}
  >
    <button type="button" className="view-control-trigger" aria-label={label} title={label}>
      <Icon size={17} aria-hidden="true" />
      <span>{label}</span>
    </button>
  </Popover>
);

const ViewOptionButtons = ({ items, onChoose }) => (
  <div className="view-option-grid">
    {items.map(({ key, label }) => (
      <button key={key} type="button" className="view-option-button" onClick={() => onChoose(key)}>
        {label}
      </button>
    ))}
  </div>
);

const NavigationModeToggle = ({ mode, onChange }) => (
  <div role="group" aria-label="Pointer navigation mode" className="navigation-mode-toggle">
    {[
      { key: 'orbit', label: 'Orbit', Icon: RotateCw },
      { key: 'pan', label: 'Pan', Icon: Hand },
      { key: 'free-orbit', label: 'Free Orbit', Icon: Orbit },
    ].map(({ key, label, Icon }) => (
      <button
        key={key}
        type="button"
        aria-pressed={mode === key}
        title={`${label}: drag to ${key === 'orbit' ? 'rotate' : 'move'} the view`}
        onClick={() => onChange(key)}
      >
        <Icon size={15} aria-hidden="true" />
        <span>{label}</span>
      </button>
    ))}
  </div>
);

const ProjectionModeToggle = ({ mode, onChange }) => (
  <div role="group" aria-label="Camera projection" className="projection-mode-toggle">
    {[
      { key: 'perspective', label: 'Perspective' },
      { key: 'parallel', label: 'Parallel' },
    ].map(({ key, label }) => (
      <button
        key={key}
        type="button"
        aria-pressed={mode === key}
        title={`${label} projection`}
        onClick={() => onChange(key)}
      >
        {React.createElement(key === 'perspective' ? Orbit : PanelsTopLeft, { size: 15, 'aria-hidden': true })}
        {label}
      </button>
    ))}
  </div>
);

export const ViewerToolbar = ({
  onSelectOrthographicView,
  onSelectIsometricView,
  onViewportLayoutChange,
  navigationMode,
  onNavigationModeChange,
  projectionMode,
  onProjectionModeChange,
}) => (
  <div
    className="viewer-view-toolbar"
    style={{
      position: 'relative',
      zIndex: 1,
      width: '100%',
      display: 'flex',
      flexWrap: 'wrap',
      alignItems: 'center',
      gap: 8,
      padding: 0,
      pointerEvents: 'auto',
    }}
  >
    <ViewControlPopover label="Orthographic" icon={Box}>
      <ViewOptionButtons items={ORTHOGRAPHIC_VIEWS} onChoose={onSelectOrthographicView} />
    </ViewControlPopover>
    <ViewControlPopover label="Isometric" icon={PanelsTopLeft}>
      <ViewOptionButtons items={ISOMETRIC_VIEWS} onChoose={onSelectIsometricView} />
    </ViewControlPopover>
    <ViewControlPopover label="Viewport" icon={LayoutGrid}>
      <ViewOptionButtons items={VIEWPORT_LAYOUTS} onChoose={onViewportLayoutChange} />
    </ViewControlPopover>
    <ViewControlPopover label="Navigation" icon={Orbit}>
      <NavigationModeToggle mode={navigationMode} onChange={onNavigationModeChange} />
    </ViewControlPopover>
    <ViewControlPopover label="Projection" icon={PanelsTopLeft}>
      <ProjectionModeToggle mode={projectionMode} onChange={onProjectionModeChange} />
    </ViewControlPopover>
  </div>
);

const NavigationCube = ({ handleCubeClick, handleHomeClick, handleViewStep, cameraRef, controlsRef }) => {
  const viewStepButtons = [
    { direction: 'up', Icon: ArrowUp, top: 0, left: 62 },
    { direction: 'left', Icon: ArrowLeft, top: 62, left: 0 },
    { direction: 'right', Icon: ArrowRight, top: 62, left: 124 },
    { direction: 'down', Icon: ArrowDown, top: 124, left: 62 },
  ];

  return (
    <div
      className="nav-cube-container navigation-widget"
      style={{
        position: 'absolute',
        top: '22px',
        right: '22px',
        width: '150px',
        height: '208px',
        zIndex: 1000,
        pointerEvents: 'auto',
        userSelect: 'none',
        touchAction: 'none',
      }}
    >
      {viewStepButtons.map(({ direction, Icon, top, left }) => (
        <button
          key={direction}
          type="button"
          aria-label={`Rotate view ${direction}`}
          title={`Rotate view ${direction}`}
          onClick={() => handleViewStep(direction)}
          style={{
            position: 'absolute',
            top,
            left,
            zIndex: 2,
            width: '26px',
            height: '26px',
            padding: 0,
            display: 'grid',
            placeItems: 'center',
            border: '1px solid #059669',
            borderRadius: '5px',
            background: 'rgba(255, 255, 255, 0.96)',
            color: '#059669',
            cursor: 'pointer',
            boxShadow: '0 2px 8px rgba(0, 0, 0, 0.16)',
          }}
        >
          {React.createElement(Icon, { size: 14, 'aria-hidden': true })}
        </button>
      ))}
      <button
        type="button"
        aria-label="Home view"
        title="Home / Isometric View"
        onClick={handleHomeClick}
        className="home-button"
        style={{
          position: 'absolute',
          top: '174px',
          right: '0',
          zIndex: 2,
          width: '76px',
          height: '30px',
          padding: '0 8px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '5px',
          border: '1px solid #059669',
          borderRadius: '6px',
          background: 'rgba(255, 255, 255, 0.96)',
          color: '#059669',
          fontSize: '11px',
          fontWeight: 600,
          cursor: 'pointer',
          boxShadow: '0 2px 8px rgba(0, 0, 0, 0.2)',
        }}
      >
        <HomeOutlined />
        <span>Home</span>
      </button>
      <Canvas
        style={{ position: 'absolute', top: 0, left: 0, width: '150px', height: '150px', touchAction: 'none' }}
        camera={{
          position: [4, 4, 4],
          fov: 35,
        }}
        gl={{ alpha: true, antialias: true }}
      >
        <ambientLight intensity={1.5} />
        <directionalLight
          position={[5, 5, 5]}
          intensity={2}
        />

        <NavigationCubeContent
          cameraRef={cameraRef}
          controlsRef={controlsRef}
          handleCubeClick={handleCubeClick}
        />

        <OrbitControls
          enableZoom={false}
          enablePan={false}
          enableRotate={false}
        />
      </Canvas>
    </div>
  );
};

const NavigationCubeContent = ({ cameraRef, controlsRef, handleCubeClick }) => {
  const navigationGroupRef = useRef(null);
  const cameraQuaternionRef = useRef(new THREE.Quaternion());
  const viewQuaternionRef = useRef(new THREE.Quaternion());
  const targetRef = useRef(new THREE.Vector3());

  useFrame(() => {
    const navigationGroup = navigationGroupRef.current;
    const camera = cameraRef?.current;
    if (!navigationGroup || !camera) return;

    updateCubeFromCamera(
      navigationGroup,
      camera,
      cameraQuaternionRef.current,
      viewQuaternionRef.current,
      targetRef.current,
      controlsRef?.current?.target
    );
  });

  return (
    <group ref={navigationGroupRef}>
      {/* Navigation Cube */}
      <group>
          <mesh
          >
            <boxGeometry args={[1.8, 1.8, 1.8]} />
            <meshStandardMaterial color="#dfe5ea" roughness={0.72} metalness={0.05} />
          </mesh>

          {[
            { face: 'front', position: [0, 0, 0.91], rotation: [0, 0, 0] },
            { face: 'back', position: [0, 0, -0.91], rotation: [0, Math.PI, 0] },
            { face: 'right', position: [0.91, 0, 0], rotation: [0, Math.PI / 2, 0] },
            { face: 'left', position: [-0.91, 0, 0], rotation: [0, -Math.PI / 2, 0] },
            { face: 'top', position: [0, 0.91, 0], rotation: [-Math.PI / 2, 0, 0] },
            { face: 'bottom', position: [0, -0.91, 0], rotation: [Math.PI / 2, 0, 0] },
          ].map(({ face, position, rotation }) => (
            <mesh
              key={face}
              position={position}
              rotation={rotation}
              onClick={(event) => {
                event.stopPropagation();
                handleCubeClick(face);
              }}
              onPointerOver={() => {
                document.body.style.cursor = 'pointer';
              }}
              onPointerOut={() => {
                document.body.style.cursor = 'default';
              }}
            >
              <planeGeometry args={[1.7, 1.7]} />
              <meshBasicMaterial transparent opacity={0} depthWrite={false} />
            </mesh>
          ))}

          {[ 
            ['top_front_right', [0.78, 0.78, 0.78]],
            ['top_front_left', [-0.78, 0.78, 0.78]],
            ['top_back_right', [0.78, 0.78, -0.78]],
            ['top_back_left', [-0.78, 0.78, -0.78]],
            ['bottom_front_right', [0.78, -0.78, 0.78]],
            ['bottom_front_left', [-0.78, -0.78, 0.78]],
            ['bottom_back_right', [0.78, -0.78, -0.78]],
            ['bottom_back_left', [-0.78, -0.78, -0.78]],
          ].map(([view, position]) => (
            <mesh
              key={view}
              position={position}
              onClick={(event) => {
                event.stopPropagation();
                handleCubeClick(view);
              }}
            >
              <sphereGeometry args={[0.16, 8, 8]} />
              <meshBasicMaterial transparent opacity={0} depthWrite={false} />
            </mesh>
          ))}

          {/* FRONT */}
          <Text
            position={[0, 0, 0.92]}
            rotation={[0, 0, 0]}
            fontSize={0.27}
            color="#4d4d4d"
            anchorX="center"
            anchorY="middle"
            onClick={() => handleCubeClick('front')}
          >
            FRONT
          </Text>

          {/* RIGHT */}
          <Text
            position={[0.92, 0, 0]}
            rotation={[0, Math.PI / 2, 0]}
            fontSize={0.25}
            color="#4d4d4d"
            anchorX="center"
            anchorY="middle"
            onClick={() => handleCubeClick('right')}
          >
            RIGHT
          </Text>

          {/* BACK */}
          <Text
            position={[0, 0, -0.92]}
            rotation={[0, Math.PI, 0]}
            fontSize={0.25}
            color="#4d4d4d"
            anchorX="center"
            anchorY="middle"
            onClick={() => handleCubeClick('back')}
          >
            BACK
          </Text>

          {/* LEFT */}
          <Text
            position={[-0.92, 0, 0]}
            rotation={[0, -Math.PI / 2, 0]}
            fontSize={0.25}
            color="#4d4d4d"
            anchorX="center"
            anchorY="middle"
            onClick={() => handleCubeClick('left')}
          >
            LEFT
          </Text>

          {/* TOP */}
          <Text
            position={[0, 0.92, 0]}
            rotation={[-Math.PI / 2, 0, 0]}
            fontSize={0.27}
            color="#4d4d4d"
            anchorX="center"
            anchorY="middle"
            onClick={() => handleCubeClick('top')}
          >
            TOP
          </Text>

          {/* BOTTOM */}
          <Text
            position={[0, -0.92, 0]}
            rotation={[Math.PI / 2, 0, 0]}
            fontSize={0.25}
            color="#4d4d4d"
            anchorX="center"
            anchorY="middle"
            onClick={() => handleCubeClick('bottom')}
          >
            BOTTOM
          </Text>
      </group>

        {/* Z Axis */}
        <group>
          <line>
            <bufferGeometry
              attach="geometry"
              onUpdate={(geometry) => {
                geometry.setFromPoints([
                  new THREE.Vector3(-1.0, 1.0, 0),
                  new THREE.Vector3(-1.0, 2.0, 0),
                ]);
              }}
            />
            <lineBasicMaterial color="#4b5cff" linewidth={2} />
          </line>

          <Text
            position={[-1.0, 2.15, 0]}
            fontSize={0.3}
            color="#4b5cff"
          >
            Z
          </Text>
        </group>

      {/* X Axis */}
        <group>
          <line>
            <bufferGeometry
              attach="geometry"
              onUpdate={(geometry) => {
                geometry.setFromPoints([
                  new THREE.Vector3(0.7, -0.9, 0),
                  new THREE.Vector3(1.6, -1.5, 0),
                ]);
              }}
            />
            <lineBasicMaterial color="#ff3b30" linewidth={2} />
          </line>

          <Text
            position={[1.75, -1.6, 0]}
            fontSize={0.3}
            color="#ff3b30"
          >
            X
          </Text>
      </group>
    </group>
  );
};

const updateCubeFromCamera = (
  navigationGroup,
  camera,
  cameraQuaternion,
  viewQuaternion,
  target,
  controlsTarget
) => {
  camera.updateMatrixWorld(true);
  camera.getWorldQuaternion(cameraQuaternion);

  if (controlsTarget) {
    target.copy(controlsTarget);
    const lookAtMatrix = new THREE.Matrix4().lookAt(camera.position, target, camera.up);
    viewQuaternion.setFromRotationMatrix(lookAtMatrix);
    navigationGroup.quaternion.copy(viewQuaternion);
  } else {
    navigationGroup.quaternion.copy(cameraQuaternion);
  }
};

const ViewerSection = ({
  handleCubeClick,
  handleHomeClick,
  handleViewStep,
  viewportLayout,
  cameraRef,
  controlsRef,
}) => {
  return (
    <div
      className="viewer-section"
      style={{
        position: 'absolute',
        inset: 0,
        width: '100%',
        height: '100%',
        pointerEvents: 'none',
      }}
    >
      {(VIEWPORT_GUIDES[viewportLayout] || []).map((viewport) => (
        <div
          key={viewport.label}
          aria-hidden="true"
          style={{
            position: 'absolute',
            left: viewport.left,
            top: viewport.top,
            width: viewport.width,
            height: viewport.height,
            border: '1px solid rgba(255, 255, 255, 0.62)',
            boxShadow: 'inset 0 0 0 1px rgba(15, 23, 42, 0.38)',
            pointerEvents: 'none',
          }}
        >
          <span
            style={{
              position: 'absolute',
              top: 7,
              left: 8,
              padding: '3px 6px',
              borderRadius: 3,
              background: 'rgba(15, 23, 42, 0.72)',
              color: '#fff',
              fontSize: 10,
              fontWeight: 600,
            }}
          >
            {viewport.label}
          </span>
        </div>
      ))}
      <NavigationCube
        handleCubeClick={handleCubeClick}
        handleHomeClick={handleHomeClick}
        handleViewStep={handleViewStep}
        cameraRef={cameraRef}
        controlsRef={controlsRef}
      />
    </div>
  );
};

export default ViewerSection;