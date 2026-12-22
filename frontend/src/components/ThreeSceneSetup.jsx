import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls';
import { TrackballControls } from 'three/addons/controls/TrackballControls.js';
import { message } from 'antd';

export const DEFAULT_MIN_ZOOM_DISTANCE = 3;
export const DEFAULT_MAX_ZOOM_DISTANCE = 20;
export const DEFAULT_ZOOM_STEP = 1;
export const HOME_ISOMETRIC_DIRECTION = new THREE.Vector3(1, 1, 1).normalize();

// Initialize cube navigation scene
export const initCubeScene = (cubeCanvasRef) => {
  if (!cubeCanvasRef.current) return null;

  const width = 120;
  const height = 120;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(50, 1, 0.1, 1000);
  camera.position.set(3, 3, 3);
  camera.lookAt(0, 0, 0);

  const renderer = new THREE.WebGLRenderer({
    canvas: cubeCanvasRef.current,
    antialias: true,
    alpha: true,
  });
  renderer.setSize(width, height);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

  const geometry = new THREE.BoxGeometry(2, 2, 2);
  const materials = [
    new THREE.MeshBasicMaterial({ color: 0xB0B0B0, transparent: true, opacity: 0.8 }),
    new THREE.MeshBasicMaterial({ color: 0x888888, transparent: true, opacity: 0.8 }),
    new THREE.MeshBasicMaterial({ color: 0xD3D3D3, transparent: true, opacity: 0.8 }),
    new THREE.MeshBasicMaterial({ color: 0x6E6E6E, transparent: true, opacity: 0.8 }),
    new THREE.MeshBasicMaterial({ color: 0xA9A9A9, transparent: true, opacity: 0.8 }),
    new THREE.MeshBasicMaterial({ color: 0x505050, transparent: true, opacity: 0.8 }),
  ];

  const cube = new THREE.Mesh(geometry, materials);
  
  const edges = new THREE.EdgesGeometry(geometry);
  const line = new THREE.LineSegments(edges, new THREE.LineBasicMaterial({ color: 0x333333 }));
  cube.add(line);
  
  scene.add(cube);

  const ambientLight = new THREE.AmbientLight(0xffffff, 0.8);
  scene.add(ambientLight);

  return { scene, camera, cube, renderer };
};

// Initialize main THREE.js scene
export const initMainScene = (containerRef, lights, lightRefs, groundPlaneRef, ambientLightRef, shadows) => {
  if (!containerRef.current) return null;

  if (containerRef.current.firstChild) {
    containerRef.current.innerHTML = '';
  }

  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#e8e8e8');

  const camera = new THREE.PerspectiveCamera(
    45,
    containerRef.current.clientWidth / containerRef.current.clientHeight,
    0.1,
    1000
  );
  camera.position.set(6, 6, 6);

  const renderer = new THREE.WebGLRenderer({ 
    antialias: true,
    alpha: false,
  });
  renderer.setSize(containerRef.current.clientWidth, containerRef.current.clientHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = shadows;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.2;
  containerRef.current.appendChild(renderer.domElement);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.05;
  controls.zoomSpeed = 1.2;
  controls.enableZoom = true;
  controls.enablePan = true;
  controls.minPolarAngle = 0;
  controls.maxPolarAngle = Math.PI;
  controls.rotateSpeed = 0.8;
  controls.panSpeed = 0.8;
  controls.minDistance = DEFAULT_MIN_ZOOM_DISTANCE;
  controls.maxDistance = DEFAULT_MAX_ZOOM_DISTANCE;
  controls.minZoom = 0.2;
  controls.maxZoom = 20;

  // Reduced ambient light for better contrast
  const ambientLight = new THREE.AmbientLight(0xffffff, 0.15);
  scene.add(ambientLight);
  ambientLightRef.current = ambientLight;

  // Add directional lights with stronger settings
  lights.forEach((light) => {
    const dirLight = new THREE.DirectionalLight(light.color, light.intensity);
    dirLight.position.set(...light.position);
    
    // Key light (light1) - main light source with shadows
    if (light.id === 'light1') {
      dirLight.castShadow = shadows;
      
      const target = new THREE.Object3D();
      target.position.set(0, 0, 0);
      scene.add(target);
      dirLight.target = target;
      
      // Enhanced shadow settings
      dirLight.shadow.mapSize.width = 2048;
      dirLight.shadow.mapSize.height = 2048;
      dirLight.shadow.camera.near = 0.5;
      dirLight.shadow.camera.far = 50;
      dirLight.shadow.camera.left = -15;
      dirLight.shadow.camera.right = 15;
      dirLight.shadow.camera.top = 15;
      dirLight.shadow.camera.bottom = -15;
      dirLight.shadow.bias = -0.0005;
      dirLight.shadow.normalBias = 0.02;
    }
    
    scene.add(dirLight);
    lightRefs.current[light.id] = dirLight;
  });

  // Enhanced ground plane for shadows
  const planeGeometry = new THREE.PlaneGeometry(40, 40);
  const planeMaterial = new THREE.ShadowMaterial({ 
    opacity: 0.4,
    color: 0x000000
  });
  const plane = new THREE.Mesh(planeGeometry, planeMaterial);
  plane.rotation.x = -Math.PI / 2;
  plane.position.y = -2.5;
  plane.receiveShadow = true;
  plane.visible = shadows;
  scene.add(plane);
  groundPlaneRef.current = plane;

  return { scene, camera, renderer, controls };
};

const createNavigationControls = (mode, camera, renderer, target, previousControls) => {
  const controls = mode === 'free-orbit'
    ? new TrackballControls(camera, renderer.domElement)
    : new OrbitControls(camera, renderer.domElement);

  controls.target.copy(target);
  controls.enabled = previousControls?.enabled ?? true;
  controls.minDistance = previousControls?.minDistance ?? DEFAULT_MIN_ZOOM_DISTANCE;
  controls.maxDistance = previousControls?.maxDistance ?? DEFAULT_MAX_ZOOM_DISTANCE;
  controls.minZoom = previousControls?.minZoom ?? 0.2;
  controls.maxZoom = previousControls?.maxZoom ?? 20;
  controls.zoomSpeed = 1.2;
  controls.panSpeed = 0.8;
  controls.userData = { ...(previousControls?.userData || {}) };

  if (controls instanceof TrackballControls) {
    controls.rotateSpeed = 1.4;
    controls.dynamicDampingFactor = 0.08;
  } else {
    controls.enableDamping = true;
    controls.dampingFactor = 0.05;
    controls.enableZoom = true;
    controls.enablePan = true;
    controls.minPolarAngle = 0;
    controls.maxPolarAngle = Math.PI;
    controls.rotateSpeed = 0.8;
    controls.mouseButtons.LEFT = mode === 'pan' ? THREE.MOUSE.PAN : THREE.MOUSE.ROTATE;
    controls.mouseButtons.RIGHT = mode === 'pan' ? THREE.MOUSE.ROTATE : THREE.MOUSE.PAN;
    controls.touches.ONE = mode === 'pan' ? THREE.TOUCH.PAN : THREE.TOUCH.ROTATE;
  }

  return controls;
};

export const setCameraNavigationMode = (mode, cameraRef, rendererRef, controlsRef) => {
  const camera = cameraRef.current;
  const renderer = rendererRef.current;
  const currentControls = controlsRef.current;
  if (!camera || !renderer || !currentControls) return;

  const needsTrackball = mode === 'free-orbit';
  const hasTrackball = currentControls instanceof TrackballControls;
  if (needsTrackball !== hasTrackball) {
    if (!needsTrackball) {
      camera.up.set(0, 1, 0);
      camera.lookAt(currentControls.target);
    }
    const activeControls = createNavigationControls(
      mode,
      camera,
      renderer,
      currentControls.target.clone(),
      currentControls
    );
    currentControls.dispose();
    controlsRef.current = activeControls;
  } else if (!hasTrackball) {
    currentControls.mouseButtons.LEFT = mode === 'pan' ? THREE.MOUSE.PAN : THREE.MOUSE.ROTATE;
    currentControls.mouseButtons.RIGHT = mode === 'pan' ? THREE.MOUSE.ROTATE : THREE.MOUSE.PAN;
    currentControls.touches.ONE = mode === 'pan' ? THREE.TOUCH.PAN : THREE.TOUCH.ROTATE;
  }

  controlsRef.current.update();
};

export const setCameraProjectionMode = (mode, cameraRef, rendererRef, controlsRef, navigationMode) => {
  const camera = cameraRef.current;
  const renderer = rendererRef.current;
  const currentControls = controlsRef.current;
  if (!camera || !renderer || !currentControls) return;
  if (mode === 'parallel' && camera.isOrthographicCamera) return;
  if (mode === 'perspective' && camera.isPerspectiveCamera) return;

  const target = currentControls.target.clone();
  const offset = camera.position.clone().sub(target);
  const distance = Math.max(offset.length(), 0.1);
  const direction = offset.normalize();
  const aspect = renderer.domElement.clientWidth / Math.max(renderer.domElement.clientHeight, 1);
  const fov = THREE.MathUtils.degToRad(camera.isPerspectiveCamera ? camera.fov : 45);
  const halfHeight = camera.isPerspectiveCamera
    ? distance * Math.tan(fov / 2) / camera.zoom
    : (camera.top - camera.bottom) / (2 * camera.zoom);
  let nextCamera;

  if (mode === 'parallel') {
    nextCamera = new THREE.OrthographicCamera(
      -halfHeight * aspect,
      halfHeight * aspect,
      halfHeight,
      -halfHeight,
      camera.near,
      camera.far
    );
    nextCamera.position.copy(camera.position);
  } else {
    const perspectiveDistance = halfHeight / Math.tan(THREE.MathUtils.degToRad(45) / 2);
    nextCamera = new THREE.PerspectiveCamera(45, aspect, camera.near, camera.far);
    nextCamera.position.copy(target).addScaledVector(direction, perspectiveDistance);
  }

  nextCamera.up.copy(camera.up);
  nextCamera.rotation.order = 'YXZ';
  nextCamera.quaternion.copy(camera.quaternion);
  nextCamera.userData = { ...camera.userData };
  nextCamera.updateProjectionMatrix();

  const nextControls = createNavigationControls(
    navigationMode,
    nextCamera,
    renderer,
    target,
    currentControls
  );
  currentControls.dispose();
  cameraRef.current = nextCamera;
  controlsRef.current = nextControls;
  nextControls.update();
};

// Create shader material for light visualization
export const createShaderMaterial = (litSideColor, shadowSideColor) => {
  return new THREE.ShaderMaterial({
    uniforms: {
      lightDirection: { value: new THREE.Vector3(1, 0, 0) },
      litColor: { value: new THREE.Color(litSideColor) },
      shadowColor: { value: new THREE.Color(shadowSideColor) },
    },
    vertexShader: `
      varying vec3 vNormal;
      varying vec3 vPosition;
      
      void main() {
        vNormal = normalize(normalMatrix * normal);
        vPosition = position;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform vec3 lightDirection;
      uniform vec3 litColor;
      uniform vec3 shadowColor;
      varying vec3 vNormal;
      varying vec3 vPosition;
      
      void main() {
        vec3 normalizedLightDir = normalize(lightDirection);
        float lightDot = dot(vNormal, normalizedLightDir);
        
        // Smooth transition between lit and shadow sides
        float mixFactor = smoothstep(-0.3, 0.3, lightDot);
        
        vec3 finalColor = mix(shadowColor, litColor, mixFactor);
        
        // Add subtle shading for depth
        float shading = max(0.3, lightDot * 0.5 + 0.5);
        finalColor *= shading;
        
        gl_FragColor = vec4(finalColor, 1.0);
      }
    `,
  });
};

const removeVisualEdges = (mesh) => {
  if (!mesh || !mesh.userData) return;

  const edge = mesh.userData.visualEdge;
  if (edge) {
    mesh.remove(edge);
    if (edge.geometry) edge.geometry.dispose();
    if (edge.material) edge.material.dispose();
    mesh.userData.visualEdge = null;
  }

};

const cloneMaterial = (material) => {
  if (!material) return new THREE.MeshStandardMaterial({ color: 0xbfc7d5 });

  if (Array.isArray(material)) {
    return material.map((entry) => cloneMaterial(entry));
  }

  if (material.clone) {
    return material.clone();
  }

  return new THREE.MeshStandardMaterial({ color: 0xbfc7d5 });
};

const disposeMaterialTextures = (material) => {
  if (!material) return;

  ['map', 'alphaMap', 'aoMap', 'bumpMap', 'displacementMap', 'emissiveMap', 'glossinessMap', 'metalnessMap', 'normalMap', 'roughnessMap'].forEach((key) => {
    if (material[key]) {
      material[key].dispose();
      material[key] = null;
    }
  });

  material.envMap = null;
};

const disposeImportedMaterial = (material) => {
  if (Array.isArray(material)) {
    material.forEach(disposeImportedMaterial);
    return;
  }

  if (!material) return;
  disposeMaterialTextures(material);
  material.dispose();
};

const disposeStyleMaterial = (material, originalMaterial) => {
  if (!material || material === originalMaterial) return;

  if (Array.isArray(material)) {
    material.forEach((entry) => disposeStyleMaterial(entry, originalMaterial));
    return;
  }

  material.dispose();
};

const createCadMaterial = (materialProps) => {
  const material = new THREE.MeshStandardMaterial({
    color: materialProps.color,
    roughness: materialProps.roughness,
    metalness: materialProps.metalness,
  });

  disposeMaterialTextures(material);
  return material;
};

export const applyVisualStyle = (modelGroup, visualStyle = 'shaded') => {
  if (!modelGroup) return;

  modelGroup.traverse((obj) => {
    if (!obj.isMesh || !obj.geometry) return;

    removeVisualEdges(obj);
    if (!obj.userData.originalMaterial) {
      obj.userData.originalMaterial = cloneMaterial(obj.material);
    }

    const originalMaterial = obj.userData.originalMaterial;
    const baseMaterial = cloneMaterial(obj.userData.originalMaterial);
    disposeStyleMaterial(obj.material, originalMaterial);
    const wireframeMode = visualStyle.includes('wireframe');
    const sketchyMode = visualStyle === 'sketchy';
    const xrayMode = visualStyle === 'xray';
    const conceptualMode = visualStyle === 'conceptual';
    const hiddenEdgesMode = visualStyle.includes('hidden') || sketchyMode;
    const visibleEdgesOnly = visualStyle.includes('visible') || conceptualMode;

    const isPlainWireframe = visualStyle === 'wireframe';
    const isHiddenWireframe = visualStyle === 'wireframe_hidden_edges';
    const isVisibleWireframe = visualStyle === 'wireframe_visible_edges_only';

    if (isPlainWireframe) {
      const wireframeMaterial = new THREE.MeshBasicMaterial({
        color: 0x808080,
        wireframe: true,
        depthTest: false,
        depthWrite: false,
      });
      obj.material = wireframeMaterial;
      return;
    }

    if (isHiddenWireframe || isVisibleWireframe) {
      obj.material = new THREE.MeshBasicMaterial({
        color: 0x808080,
        transparent: true,
        opacity: 0,
        depthWrite: isVisibleWireframe,
        colorWrite: false,
      });
    } else if (Array.isArray(baseMaterial)) {
      obj.material = baseMaterial.map((material) => material.clone());
    } else {
      obj.material = baseMaterial;
    }

    if (xrayMode) {
      obj.material = new THREE.MeshStandardMaterial({
        color: 0x8bd5f5,
        roughness: 0.8,
        transparent: true,
        opacity: 0.24,
        depthTest: false,
        depthWrite: false,
        side: THREE.DoubleSide,
      });
    } else if (sketchyMode || conceptualMode) {
      const materials = Array.isArray(obj.material) ? obj.material : [obj.material];
      materials.forEach((material) => {
        if (!material.color) return;
        if (sketchyMode) {
          material.color.lerp(new THREE.Color('#e9e3d5'), 0.28);
          material.roughness = 1;
        }
        if (conceptualMode && 'flatShading' in material) {
          material.flatShading = true;
          material.needsUpdate = true;
        }
      });
    }

    if (visualStyle === 'shaded' || visualStyle === 'wireframe') return;

    const edgeMaterial = new THREE.LineBasicMaterial({
      color: xrayMode ? 0x67e8f9 : sketchyMode ? 0x57534e : conceptualMode ? 0x374151 : wireframeMode ? 0x808080 : 0x1f2937,
      depthTest: xrayMode ? false : isVisibleWireframe || visibleEdgesOnly ? true : !hiddenEdgesMode,
      depthWrite: false,
      transparent: xrayMode || hiddenEdgesMode && !isVisibleWireframe,
      opacity: xrayMode ? 0.9 : sketchyMode ? 0.62 : hiddenEdgesMode && !isVisibleWireframe ? 0.45 : 1,
    });

    const edgeGeometry = new THREE.EdgesGeometry(obj.geometry);
    const edgeSegments = new THREE.LineSegments(edgeGeometry, edgeMaterial);
    edgeSegments.renderOrder = 2;
    edgeSegments.name = 'visual-edge';
    obj.add(edgeSegments);
    obj.userData.visualEdge = edgeSegments;

    if (visibleEdgesOnly || isVisibleWireframe) {
      edgeSegments.material.depthTest = true;
      edgeSegments.material.depthWrite = true;
      edgeSegments.material.transparent = false;
      edgeSegments.material.opacity = 1;
    }
  });
};

// Load 3D model
export const loadModel = (
  modelUrl,
  sceneRef,
  cameraRef,
  controlsRef,
  currentModelRef,
  materialProps,
  lightVisualization,
  litSideColor,
  shadowSideColor,
  shadows,
  visualStyle = 'shaded',
  onError = null
) => {
  if (!sceneRef.current) return;

  if (currentModelRef.current) {
    sceneRef.current.remove(currentModelRef.current);
  }

  const loader = new GLTFLoader();
  message.loading({ content: 'Loading model...', key: 'load' });

  loader.load(
    modelUrl,
    (gltf) => {
      const model = gltf.scene;

      const box = new THREE.Box3().setFromObject(model);
      const size = box.getSize(new THREE.Vector3());
      const center = box.getCenter(new THREE.Vector3());

      const modelGroup = new THREE.Group();
      
      model.position.sub(center);
      modelGroup.add(model);

      const maxDim = Math.max(size.x, size.y, size.z);
      const scale = 5 / maxDim;
      modelGroup.scale.setScalar(scale);

      const normalizedBox = new THREE.Box3().setFromObject(modelGroup);
      const normalizedSize = normalizedBox.getSize(new THREE.Vector3());
      const normalizedMaxDim = Math.max(normalizedSize.x, normalizedSize.y, normalizedSize.z);
      const minZoomDistance = Math.max(normalizedMaxDim * 0.6, 1);
      const maxZoomDistance = Math.max(normalizedMaxDim * 4, minZoomDistance + DEFAULT_ZOOM_STEP);
      controlsRef.current.minDistance = minZoomDistance;
      controlsRef.current.maxDistance = maxZoomDistance;

      const sphere = normalizedBox.getBoundingSphere(new THREE.Sphere());
      const camera = cameraRef.current;
      const fitDistance = camera.isOrthographicCamera
        ? sphere.radius * 3
        : (sphere.radius / Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2)) * 1.25;
      const defaultDistance = Math.min(
        Math.max(fitDistance, minZoomDistance),
        maxZoomDistance
      );
      camera.userData.viewTransitionId = (camera.userData.viewTransitionId || 0) + 1;
      if (camera.isOrthographicCamera) {
        const halfHeight = sphere.radius * 1.25;
        const aspect = camera.right / camera.top;
        camera.left = -halfHeight * aspect;
        camera.right = halfHeight * aspect;
        camera.top = halfHeight;
        camera.bottom = -halfHeight;
        camera.zoom = 1;
        camera.updateProjectionMatrix();
      }
      const defaultDirection = HOME_ISOMETRIC_DIRECTION.clone();
      const modelCenter = new THREE.Vector3(0, 0, 0);
      camera.position.copy(modelCenter).add(defaultDirection.clone().multiplyScalar(defaultDistance));
      camera.up.set(0, 1, 0);
      camera.lookAt(modelCenter);
      camera.userData.initialPosition = camera.position.clone();
      controlsRef.current.userData.initialTarget = modelCenter.clone();

      model.traverse((child) => {
        if (child.isMesh) {
          if (!child.geometry.attributes.normal) {
            child.geometry.computeVertexNormals();
          }

          const importedMaterial = cloneMaterial(child.material);
          child.material = lightVisualization
            ? createShaderMaterial(litSideColor, shadowSideColor)
            : importedMaterial;
          child.castShadow = shadows;
          child.receiveShadow = shadows;
        }
      });

      sceneRef.current.add(modelGroup);
      currentModelRef.current = modelGroup;
      applyVisualStyle(modelGroup, visualStyle);

      controlsRef.current.target.set(0, 0, 0);
      controlsRef.current.update();

      const initialCameraPos = cameraRef.current.position.clone();
      const startPos = cameraRef.current.position.clone();
      const duration = 1000;
      const startTime = performance.now();

      const animateCamera = (currentTime) => {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        const easeProgress = progress < 0.5 
          ? 2 * progress * progress 
          : 1 - Math.pow(-2 * progress + 2, 2) / 2;
        
        cameraRef.current.position.lerpVectors(startPos, initialCameraPos, easeProgress);
        controlsRef.current.update();
        
        if (progress < 1) {
          requestAnimationFrame(animateCamera);
        }
      };

      requestAnimationFrame(animateCamera);

      message.success({ content: 'Model loaded!', key: 'load' });
    },
    undefined,
    (error) => {
      console.error('Load error:', error);
      message.error({ content: 'Failed to load model', key: 'load' });
      if (typeof onError === 'function') {
        onError(error);
      }
    }
  );
};

export const zoomCameraByStep = (
  cameraRef,
  controlsRef,
  direction,
  zoomStep = DEFAULT_ZOOM_STEP
) => {
  const camera = cameraRef.current;
  const controls = controlsRef.current;
  if (!camera || !controls) return;

  const offset = new THREE.Vector3().subVectors(camera.position, controls.target);
  const distance = offset.length();
  if (distance === 0) return;

  const step = Math.abs(Number(zoomStep)) || DEFAULT_ZOOM_STEP;
  if (camera.isOrthographicCamera) {
    const zoomChange = Math.max(step * 0.1, 0.05);
    const minZoom = controls.minZoom ?? 0.2;
    const maxZoom = controls.maxZoom ?? 20;
    camera.zoom = THREE.MathUtils.clamp(
      camera.zoom * (direction === 'out' ? 1 - zoomChange : 1 + zoomChange),
      minZoom,
      maxZoom
    );
    camera.updateProjectionMatrix();
    controls.update();
    return;
  }

  const nextDistance = THREE.MathUtils.clamp(
    distance + (direction === 'out' ? step : -step),
    controls.minDistance,
    controls.maxDistance
  );

  camera.position.copy(
    controls.target.clone().add(offset.normalize().multiplyScalar(nextDistance))
  );
  controls.update();
};

const animateCameraToView = (
  camera,
  controls,
  targetPosition,
  targetTarget,
  targetUp = new THREE.Vector3(0, 1, 0),
  duration = 500
) => {
  const transitionId = (camera.userData.viewTransitionId || 0) + 1;
  camera.userData.viewTransitionId = transitionId;
  camera.updateMatrixWorld(true);
  const startPosition = camera.position.clone();
  const startTarget = controls.target.clone();
  const startQuaternion = camera.quaternion.clone();
  const targetOrientation = new THREE.Object3D();
  targetOrientation.position.copy(targetPosition);
  targetOrientation.up.copy(targetUp);
  targetOrientation.lookAt(targetTarget);
  const targetQuaternion = targetOrientation.quaternion.clone();
  const startDistance = startPosition.distanceTo(startTarget);
  const targetDistance = targetPosition.distanceTo(targetTarget);
  const startTime = performance.now();

  const animate = (currentTime) => {
    if (camera.userData.viewTransitionId !== transitionId) return;

    const progress = Math.min((currentTime - startTime) / duration, 1);
    const easedProgress = progress < 0.5
      ? 2 * progress * progress
      : 1 - Math.pow(-2 * progress + 2, 2) / 2;

    controls.target.lerpVectors(startTarget, targetTarget, easedProgress);
    const orientation = startQuaternion.clone().slerp(targetQuaternion, easedProgress);
    const distance = THREE.MathUtils.lerp(startDistance, targetDistance, easedProgress);
    const offset = new THREE.Vector3(0, 0, 1).applyQuaternion(orientation).multiplyScalar(distance);
    camera.position.copy(controls.target).add(offset);
    camera.up.set(0, 1, 0).applyQuaternion(orientation);
    camera.quaternion.copy(orientation);
    controls.update();

    if (progress < 1) {
      requestAnimationFrame(animate);
    } else {
      camera.position.copy(targetPosition);
      controls.target.copy(targetTarget);
      camera.up.copy(targetUp);
      controls.update();
    }
  };

  requestAnimationFrame(animate);
};

const getModelView = (
  camera,
  controls,
  modelGroup,
  direction,
  fitPadding = 1.25,
  up = new THREE.Vector3(0, 1, 0)
) => {
  const box = new THREE.Box3().setFromObject(modelGroup);
  if (box.isEmpty()) return null;

  const center = box.getCenter(new THREE.Vector3());
  const sphere = box.getBoundingSphere(new THREE.Sphere());
  const fitDistance = camera.isOrthographicCamera
    ? sphere.radius * 3 * fitPadding
    : (sphere.radius / Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2)) * fitPadding;
  const distance = THREE.MathUtils.clamp(fitDistance, controls.minDistance, controls.maxDistance);
  const targetPosition = center.clone().add(direction.clone().normalize().multiplyScalar(distance));

  return { center, targetPosition, up };
};

export const goToHomeView = (cameraRef, controlsRef, currentModelRef) => {
  const camera = cameraRef.current;
  const controls = controlsRef.current;
  const modelGroup = currentModelRef.current;
  if (!camera || !controls || !modelGroup) return;

  const view = getModelView(camera, controls, modelGroup, HOME_ISOMETRIC_DIRECTION);
  if (!view) return;

  animateCameraToView(camera, controls, view.targetPosition, view.center, new THREE.Vector3(0, 1, 0));
};

// Handle camera navigation to specific views
export const handleCubeClick = (face, cameraRef, controlsRef, currentModelRef) => {
  if (!controlsRef.current || !cameraRef.current || !currentModelRef.current) return;
  
  const cam = cameraRef.current;
  const controls = controlsRef.current;
  let direction;
  let up = new THREE.Vector3(0, 1, 0);
  switch (face) {
    case 'front': direction = new THREE.Vector3(0, 0, 1); break;
    case 'back': direction = new THREE.Vector3(0, 0, -1); break;
    case 'right': direction = new THREE.Vector3(1, 0, 0); break;
    case 'left': direction = new THREE.Vector3(-1, 0, 0); break;
    case 'top':
      direction = new THREE.Vector3(0, 1, 0);
      up = new THREE.Vector3(0, 0, -1);
      break;
    case 'bottom':
      direction = new THREE.Vector3(0, -1, 0);
      up = new THREE.Vector3(0, 0, 1);
      break;
    case 'top_front_right': direction = new THREE.Vector3(1, 1, 1); break;
    case 'top_front_left': direction = new THREE.Vector3(-1, 1, 1); break;
    case 'top_back_right': direction = new THREE.Vector3(1, 1, -1); break;
    case 'top_back_left': direction = new THREE.Vector3(-1, 1, -1); break;
    case 'bottom_front_right': direction = new THREE.Vector3(1, -1, 1); break;
    case 'bottom_front_left': direction = new THREE.Vector3(-1, -1, 1); break;
    case 'bottom_back_right': direction = new THREE.Vector3(1, -1, -1); break;
    case 'bottom_back_left': direction = new THREE.Vector3(-1, -1, -1); break;
    default: return;
  }

  const view = getModelView(cam, controls, currentModelRef.current, direction, 1.2);
  if (view) {
    view.up = up;
    animateCameraToView(cam, controls, view.targetPosition, view.center, view.up);
  }
};

export const stepCameraView = (viewDirection, cameraRef, controlsRef, currentModelRef) => {
  const camera = cameraRef.current;
  const controls = controlsRef.current;
  const modelGroup = currentModelRef.current;
  if (!camera || !controls || !modelGroup) return;

  const box = new THREE.Box3().setFromObject(modelGroup);
  if (box.isEmpty()) return;

  const center = box.getCenter(new THREE.Vector3());
  const offset = new THREE.Vector3().subVectors(camera.position, controls.target);
  const distance = offset.length();
  if (distance === 0) return;

  const horizontalDistance = Math.hypot(offset.x, offset.z);
  let azimuth;
  if (horizontalDistance < 1e-6) {
    const cameraRight = new THREE.Vector3(1, 0, 0).applyQuaternion(camera.quaternion);
    azimuth = Math.atan2(-cameraRight.z, cameraRight.x);
  } else {
    azimuth = Math.atan2(offset.x, offset.z);
  }

  let elevation = Math.asin(THREE.MathUtils.clamp(offset.y / distance, -1, 1));
  const angleStep = Math.PI / 4;
  if (viewDirection === 'left') azimuth -= angleStep;
  else if (viewDirection === 'right') azimuth += angleStep;
  else if (viewDirection === 'up') elevation = Math.min(elevation + angleStep, Math.PI / 2);
  else if (viewDirection === 'down') elevation = Math.max(elevation - angleStep, -Math.PI / 2);
  else return;

  const horizontalScale = Math.cos(elevation);
  const direction = new THREE.Vector3(
    Math.sin(azimuth) * horizontalScale,
    Math.sin(elevation),
    Math.cos(azimuth) * horizontalScale
  );
  const targetDistance = THREE.MathUtils.clamp(distance, controls.minDistance, controls.maxDistance);
  const targetPosition = center.clone().add(direction.multiplyScalar(targetDistance));
  const targetUp = Math.abs(horizontalScale) < 1e-6
    ? new THREE.Vector3(0, 0, elevation > 0 ? -1 : 1)
    : new THREE.Vector3(0, 1, 0);

  animateCameraToView(camera, controls, targetPosition, center, targetUp);
};

const VIEWPORT_PRESETS = {
  top: { direction: new THREE.Vector3(0, 1, 0), up: new THREE.Vector3(0, 0, -1) },
  bottom: { direction: new THREE.Vector3(0, -1, 0), up: new THREE.Vector3(0, 0, 1) },
  left: { direction: new THREE.Vector3(-1, 0, 0), up: new THREE.Vector3(0, 1, 0) },
  right: { direction: new THREE.Vector3(1, 0, 0), up: new THREE.Vector3(0, 1, 0) },
  front: { direction: new THREE.Vector3(0, 0, 1), up: new THREE.Vector3(0, 1, 0) },
  isometric: { direction: new THREE.Vector3(1, 1, 1).normalize(), up: new THREE.Vector3(0, 1, 0) },
};

const VIEWPORT_LAYOUTS = {
  'two-vertical': [
    { view: 'front', left: 0, bottom: 0, width: 0.5, height: 1 },
    { view: 'isometric', left: 0.5, bottom: 0, width: 0.5, height: 1 },
  ],
  'four-equal': [
    { view: 'top', left: 0, bottom: 0.5, width: 0.5, height: 0.5 },
    { view: 'front', left: 0.5, bottom: 0.5, width: 0.5, height: 0.5 },
    { view: 'left', left: 0, bottom: 0, width: 0.5, height: 0.5 },
    { view: 'isometric', left: 0.5, bottom: 0, width: 0.5, height: 0.5 },
  ],
  'four-right': [
    { view: 'isometric', left: 0, bottom: 0, width: 0.67, height: 1 },
    { view: 'top', left: 0.67, bottom: 0.67, width: 0.33, height: 0.33 },
    { view: 'front', left: 0.67, bottom: 0.33, width: 0.33, height: 0.34 },
    { view: 'right', left: 0.67, bottom: 0, width: 0.33, height: 0.33 },
  ],
};

export const renderConfiguredViewports = (
  renderer,
  scene,
  mainCamera,
  layout,
  width,
  height,
  currentModel,
  cameraCache
) => {
  const viewports = VIEWPORT_LAYOUTS[layout];
  if (!viewports || !currentModel || width <= 0 || height <= 0) {
    renderer.setScissorTest(false);
    renderer.setViewport(0, 0, width, height);
    renderer.render(scene, mainCamera);
    return;
  }

  if (cameraCache.model !== currentModel) {
    const bounds = new THREE.Box3().setFromObject(currentModel);
    const sphere = bounds.getBoundingSphere(new THREE.Sphere());
    cameraCache.model = currentModel;
    cameraCache.center.copy(sphere.center);
    cameraCache.radius = Math.max(sphere.radius, 0.1);
    cameraCache.cameras.clear();
  }

  renderer.setScissorTest(true);
  for (const viewport of viewports) {
    const x = Math.floor(viewport.left * width);
    const y = Math.floor(viewport.bottom * height);
    const viewportWidth = Math.max(1, Math.floor(viewport.width * width));
    const viewportHeight = Math.max(1, Math.floor(viewport.height * height));
    const aspect = viewportWidth / viewportHeight;
    const halfHeight = cameraCache.radius * 1.1;
    const preset = VIEWPORT_PRESETS[viewport.view];
    let camera = cameraCache.cameras.get(viewport.view);

    if (!camera) {
      camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.01, 1000);
      cameraCache.cameras.set(viewport.view, camera);
    }

    camera.left = -halfHeight * aspect;
    camera.right = halfHeight * aspect;
    camera.top = halfHeight;
    camera.bottom = -halfHeight;
    camera.near = 0.01;
    camera.far = cameraCache.radius * 10;
    camera.up.copy(preset.up);
    camera.position.copy(cameraCache.center).addScaledVector(preset.direction, cameraCache.radius * 4);
    camera.lookAt(cameraCache.center);
    camera.updateProjectionMatrix();

    renderer.setViewport(x, y, viewportWidth, viewportHeight);
    renderer.setScissor(x, y, viewportWidth, viewportHeight);
    renderer.clear(true, true, true);
    renderer.render(scene, camera);
  }
  renderer.setScissorTest(false);
  renderer.setViewport(0, 0, width, height);
};

// Update light position based on angle
export const updateLightPosition = (lightAngle, lightRefs, lightVisualization, currentModelRef) => {
  if (!lightRefs.current['light1']) return;

  const radius = 10;
  const angleRad = (lightAngle * Math.PI) / 180;
  
  const x = radius * Math.cos(angleRad);
  const z = radius * Math.sin(angleRad);
  const y = 6;
  
  const keyLight = lightRefs.current['light1'];
  keyLight.position.set(x, y, z);
  keyLight.target.position.set(0, 0, 0);
  keyLight.target.updateMatrixWorld();
  
  // Update shader uniform if using light visualization
  if (lightVisualization && currentModelRef.current) {
    const lightDir = new THREE.Vector3(x, y, z).normalize();
    currentModelRef.current.traverse((child) => {
      if (child.isMesh && child.material.isShaderMaterial) {
        child.material.uniforms.lightDirection.value = lightDir;
      }
    });
  }
};

// Update lights when settings change
export const updateLights = (lights, lightRefs, shadows, groundPlaneRef, rendererRef) => {
  Object.keys(lightRefs.current).forEach(lightId => {
    const light = lights.find(l => l.id === lightId);
    const lightObj = lightRefs.current[lightId];
    if (light && lightObj && lightId !== 'light1') {
      lightObj.color.set(light.color);
      lightObj.intensity = light.intensity;
      lightObj.position.set(...light.position);
    } else if (light && lightObj && lightId === 'light1') {
      lightObj.color.set(light.color);
      lightObj.intensity = light.intensity;
      lightObj.castShadow = shadows;
    }
  });

  if (groundPlaneRef.current) {
    groundPlaneRef.current.visible = shadows;
  }

  // Toggle renderer shadow map
  if (rendererRef && rendererRef.current) {
    rendererRef.current.shadowMap.enabled = shadows;
    rendererRef.current.shadowMap.needsUpdate = true;
  }
};

// Update material properties
export const updateMaterialProps = (
  currentModelRef,
  materialProps,
  shadows,
  lightVisualization,
  litSideColor,
  shadowSideColor
) => {
  if (currentModelRef.current) {
    currentModelRef.current.traverse((child) => {
      if (child.isMesh) {
        if (lightVisualization) {
          // Create shader material for visualization
          const shaderMaterial = createShaderMaterial(litSideColor, shadowSideColor);
          child.material = shaderMaterial;
        } else {
          // Use standard material
          if (child.material.isShaderMaterial) {
            child.material.dispose();
            child.material = createCadMaterial(materialProps);
          } else if (Array.isArray(child.material)) {
            child.material.forEach((material) => {
              disposeMaterialTextures(material);
              material.roughness = materialProps.roughness;
              material.metalness = materialProps.metalness;
              material.color.set(materialProps.color);
            });
          } else {
            disposeMaterialTextures(child.material);
            child.material.roughness = materialProps.roughness;
            child.material.metalness = materialProps.metalness;
            child.material.color.set(materialProps.color);
          }
        }
        child.material.needsUpdate = true;
        child.castShadow = shadows;
        child.receiveShadow = shadows;
      }
    });
  }
};
