import React, { useState, useRef, useEffect, useCallback } from 'react';
import { Layout, Typography, Button, Tooltip, message } from 'antd';
import {
  CloudUploadOutlined,
  ExpandOutlined,
  CompressOutlined,
  FullscreenOutlined,
  FullscreenExitOutlined,
  LeftOutlined,
  RightOutlined
} from '@ant-design/icons';
import * as THREE from 'three';
import '../App.css';

const { Header, Content } = Layout;
const { Title } = Typography;
import {
  initMainScene,
  loadModel as loadModelHelper,
  handleCubeClick as handleCubeClickHelper,
  updateLightPosition,
  updateLights,
  updateMaterialProps,
  applyVisualStyle,
  zoomCameraByStep,
  goToHomeView,
  stepCameraView,
  renderConfiguredViewports,
  setCameraNavigationMode,
  setCameraProjectionMode,
} from './ThreeSceneSetup';
import {
  getUploadProps,
  handleFileInputChange as handleFileInputChangeHelper,
  addFilesToQueue as addFilesToQueueHelper,
  removeFileFromQueue as removeFileFromQueueHelper,
  clearQueue as clearQueueHelper,
  handleConvertFiles as handleConvertFilesHelper,
  handleDownload as handleDownloadHelper,
  handleSelectModel as handleSelectModelHelper,
  handleReset as handleResetHelper,
  API_BASE_URL,
} from './FileHandlers';
import UploadSection from './UploadSection';
import ViewerSection, { ViewerToolbar } from './ViewerSection';
import ControlPanel from './ControlPanel';

const Converter = () => {
  const [uploading, setUploading] = useState(false);
  const [converting, setConverting] = useState(false);
  const [models, setModels] = useState(() => {
    // Load models from localStorage on initial mount
    try {
      const savedModels = localStorage.getItem('converterModels');
      return savedModels ? JSON.parse(savedModels) : [];
    } catch (error) {
      console.error('Error loading models from localStorage:', error);
      return [];
    }
  });
  const [selectedModelIndex, setSelectedModelIndex] = useState(() => {
    // Load selected index from localStorage on initial mount
    try {
      const savedIndex = localStorage.getItem('converterSelectedIndex');
      return savedIndex ? parseInt(savedIndex, 10) : 0;
    } catch (error) {
      console.error('Error loading selected index from localStorage:', error);
      return 0;
    }
  });
  const [progress, setProgress] = useState(0);
  const [sceneReady, setSceneReady] = useState(false);
  const [viewportLayout, setViewportLayout] = useState('single');
  const [navigationMode, setNavigationMode] = useState('orbit');
  const [projectionMode, setProjectionMode] = useState('perspective');
  const [queuedFiles, setQueuedFiles] = useState([]);
  const fileInputRef = useRef(null);
  const [selectedTheme, setSelectedTheme] = useState('studio');
  const [visualStyle, setVisualStyle] = useState('shaded');
  const [isRevolving, setIsRevolving] = useState(false);
  const [revolveAxis, setRevolveAxis] = useState('Y');
  const [revolveSpeed, setRevolveSpeed] = useState(0.015);
  const [rotationAxisVector, setRotationAxisVector] = useState({ x: 0, y: 1, z: 0 });
  const [centerOfExtents, setCenterOfExtents] = useState(true);
  const [isFlyMode, setIsFlyMode] = useState(false);
  const [flyStep, setFlyStep] = useState(1.05);
  const [flySensitivity, setFlySensitivity] = useState(0.0005);
  const [flyAxisMode, setFlyAxisMode] = useState('custom');
  const [flyAxisVector, setFlyAxisVector] = useState({ x: 0, y: 0, z: 1 });
  const [lightAngle, setLightAngle] = useState(0); // Rotation angle in degrees
   const [lights, setLights] = useState([
    { id: 'light1', name: 'Key Light', color: '#ffffff', intensity: 1.5, position: [5, 5, 5] },
    { id: 'light2', name: 'Fill Light', color: '#ffffff', intensity: 0.8, position: [-3, 3, 2] },
    { id: 'light3', name: 'Rim Light', color: '#ffffff', intensity: 1.0, position: [0, 3, -5] },
  ]);
  const [materialProps, setMaterialProps] = useState({
    roughness: 0.5,
    metalness: 0.5,
    color: '#cccccc'
  });
  const [shadows, setShadows] = useState(false);
  const [lightVisualization, setLightVisualization] = useState(false);
  const [litSideColor, setLitSideColor] = useState('#ff9800');
  const [shadowSideColor, setShadowSideColor] = useState('#2196f3');
  const [panelWidth, setPanelWidth] = useState(460);
  const [isPanelCollapsed, setIsPanelCollapsed] = useState(false);
  const [isPanelExpanded, setIsPanelExpanded] = useState(false);
  const [isDraggingSplitter, setIsDraggingSplitter] = useState(false);

  // Live FreeCAD status on user's laptop
  const [freeCadInfo, setFreeCadInfo] = useState({
    installed: true,
    downloading: false,
    installing: false,
    percent: 0,
    status: ''
  });

  useEffect(() => {
    if (window.electronAPI && typeof window.electronAPI.getFreeCadStatus === 'function') {
      window.electronAPI.getFreeCadStatus().then((info) => {
        if (info) setFreeCadInfo(info);
      }).catch(() => {});

      if (typeof window.electronAPI.onFreeCadStatusUpdate === 'function') {
        const unsub = window.electronAPI.onFreeCadStatusUpdate((info) => {
          if (info) setFreeCadInfo(info);
        });
        return () => {
          if (typeof unsub === 'function') unsub();
        };
      }
    } else {
      fetch(`${API_BASE_URL}/api/freecad/status`)
        .then(res => res.json())
        .then(data => {
          setFreeCadInfo({
            installed: !!data.available,
            downloading: false,
            installing: false,
            percent: data.available ? 100 : 0,
            status: data.message
          });
        })
        .catch(() => {});
    }
  }, []);

  const handleOpenFreeCadInstaller = () => {
    if (window.electronAPI && typeof window.electronAPI.openFreeCadInstaller === 'function') {
      window.electronAPI.openFreeCadInstaller();
    }
  };

  // Screen control: toggle expand / decrease for Lighting & Material section
  const handleTogglePanelExpand = () => {
    setIsPanelExpanded(prev => !prev);
    setIsPanelCollapsed(false);
  };

  // Screen control: expand 3D image to 100% full screen by collapsing the panel
  const handleCollapsePanel = () => {
    setIsPanelCollapsed(true);
  };

  // Screen control: restore / expand Lighting & Material section
  const handleRestorePanel = () => {
    setIsPanelCollapsed(false);
  };

  // Draggable splitter to resize 3D image screen and Lighting & Material section
  const handleSplitterMouseDown = (e) => {
    e.preventDefault();
    setIsDraggingSplitter(true);
    const startX = e.clientX;
    const currentWidth = isPanelExpanded ? 640 : panelWidth;

    const handleMouseMove = (moveEvent) => {
      // Dragging left increases panel (decreases 3D view), dragging right decreases panel (increases 3D view)
      const deltaX = startX - moveEvent.clientX;
      const newWidth = Math.max(280, Math.min(window.innerWidth - 300, currentWidth + deltaX));
      setPanelWidth(newWidth);
      setIsPanelExpanded(newWidth > 540);
      setIsPanelCollapsed(false);
    };

    const handleMouseUp = () => {
      setIsDraggingSplitter(false);
      document.removeEventListener('mousemove', handleMouseMove);
      document.removeEventListener('mouseup', handleMouseUp);
      window.dispatchEvent(new Event('resize'));
    };

    document.addEventListener('mousemove', handleMouseMove);
    document.addEventListener('mouseup', handleMouseUp);
  };

  useEffect(() => {
    // When panel layout or sizing changes, give DOM time to reflow then trigger resize
    const t = setTimeout(() => {
      window.dispatchEvent(new Event('resize'));
    }, 60);
    return () => clearTimeout(t);
  }, [isPanelCollapsed, isPanelExpanded, panelWidth]);

  const sceneLightsRef = useRef(lights);
  const sceneShadowsRef = useRef(shadows);
  sceneLightsRef.current = lights;
  sceneShadowsRef.current = shadows;
  
  const containerRef = useRef(null);
  const sceneRef = useRef(null);
  const cameraRef = useRef(null);
  const rendererRef = useRef(null);
  const controlsRef = useRef(null);
  const animationFrameRef = useRef(null);
  const currentModelRef = useRef(null);
  const lightRefs = useRef({});
  const groundPlaneRef = useRef(null);
  const ambientLightRef = useRef(null);
  const viewportLayoutRef = useRef(viewportLayout);
  viewportLayoutRef.current = viewportLayout;
  const viewportCameraCacheRef = useRef({
    model: null,
    center: new THREE.Vector3(),
    radius: 1,
    cameras: new Map(),
  });
  const revolveStateRef = useRef({
    isRevolving: false,
    axis: 'Y',
    axisVector: { x: 0, y: 1, z: 0 },
    speed: 0.015,
  });
  const flyStateRef = useRef({
    active: false,
    keys: new Set(),
    step: 1.05,
    sensitivity: 0.0005,
    axisMode: 'custom',
    axisVector: { x: 0, y: 0, z: 1 },
  });
  const lastFrameTimeRef = useRef(null);

  // Initialize main scene
  const initScene = useCallback(() => {
    if (!containerRef.current) return;

    const result = initMainScene(
      containerRef,
      sceneLightsRef.current,
      lightRefs,
      groundPlaneRef,
      ambientLightRef,
      sceneShadowsRef.current
    );

    if (!result) return;

    const { scene, camera, renderer, controls } = result;
    sceneRef.current = scene;
    cameraRef.current = camera;
    rendererRef.current = renderer;
    controlsRef.current = controls;
    camera.rotation.order = 'YXZ';

    const canvas = renderer.domElement;
    const handleFlyKeyDown = (event) => {
      if (!flyStateRef.current.active) return;
      const key = event.key.toLowerCase();
      if (['w', 'a', 's', 'd', 'q', 'e', 'arrowup', 'arrowdown', 'arrowleft', 'arrowright'].includes(key)) {
        event.preventDefault();
        flyStateRef.current.keys.add(key);
      }
    };
    const handleFlyKeyUp = (event) => {
      flyStateRef.current.keys.delete(event.key.toLowerCase());
    };
    const handleFlyMouseMove = (event) => {
      const flyState = flyStateRef.current;
      if (!flyState.active || document.pointerLockElement !== canvas) return;
      const activeCamera = cameraRef.current;
      if (!activeCamera) return;
      activeCamera.rotation.y -= event.movementX * flyState.sensitivity;
      activeCamera.rotation.x -= event.movementY * flyState.sensitivity;
      activeCamera.rotation.x = THREE.MathUtils.clamp(activeCamera.rotation.x, -Math.PI / 2 + 0.01, Math.PI / 2 - 0.01);
      controlsRef.current?.target.copy(activeCamera.position).add(activeCamera.getWorldDirection(new THREE.Vector3()));
    };
    const handlePointerLockChange = () => {
      if (flyStateRef.current.active && document.pointerLockElement !== canvas) {
        flyStateRef.current.active = false;
        flyStateRef.current.keys.clear();
        if (controlsRef.current) controlsRef.current.enabled = true;
        setIsFlyMode(false);
      }
    };
    document.addEventListener('keydown', handleFlyKeyDown);
    document.addEventListener('keyup', handleFlyKeyUp);
    document.addEventListener('mousemove', handleFlyMouseMove);
    document.addEventListener('pointerlockchange', handlePointerLockChange);

    camera.userData.initialPosition = camera.position.clone();
    controls.userData = controls.userData || {};
    controls.userData.initialTarget = controls.target.clone();

    const animate = (currentTime) => {
      animationFrameRef.current = requestAnimationFrame(animate);
      const deltaSeconds = lastFrameTimeRef.current === null
        ? 0
        : Math.min((currentTime - lastFrameTimeRef.current) / 1000, 0.1);
      lastFrameTimeRef.current = currentTime;

      const { isRevolving, axisVector, speed } = revolveStateRef.current;
      if (isRevolving && currentModelRef.current) {
        const rotationSpeed = (Number(speed) || 0) * deltaSeconds * 60;
        const rotationAxis = new THREE.Vector3(axisVector.x, axisVector.y, axisVector.z);
        if (rotationAxis.lengthSq() > 0) {
          currentModelRef.current.rotateOnAxis(rotationAxis.normalize(), rotationSpeed);
        }
      }

      const flyState = flyStateRef.current;
      if (flyState.active && currentModelRef.current) {
        const activeCamera = cameraRef.current;
        if (!activeCamera) return;
        const keys = flyState.keys;
        const forward = activeCamera.getWorldDirection(new THREE.Vector3());
        const up = flyState.axisMode === 'up'
          ? new THREE.Vector3(0, 1, 0)
          : new THREE.Vector3(flyState.axisVector.x, flyState.axisVector.y, flyState.axisVector.z).normalize();
        forward.addScaledVector(up, -forward.dot(up));
        if (forward.lengthSq() < 1e-8) {
          forward.set(1, 0, 0).addScaledVector(up, -up.x);
        }
        forward.normalize();
        const right = forward.clone().cross(up).normalize();
        const movement = new THREE.Vector3();
        if (keys.has('w') || keys.has('arrowup')) movement.add(forward);
        if (keys.has('s') || keys.has('arrowdown')) movement.sub(forward);
        if (keys.has('d') || keys.has('arrowright')) movement.add(right);
        if (keys.has('a') || keys.has('arrowleft')) movement.sub(right);
        if (keys.has('e')) movement.add(up);
        if (keys.has('q')) movement.sub(up);
        if (movement.lengthSq() > 0) {
          movement.normalize().multiplyScalar(flyState.step * deltaSeconds);
          activeCamera.position.add(movement);
          controlsRef.current?.target.add(movement);
        }
      }

      controlsRef.current?.update();
      renderConfiguredViewports(
        renderer,
        scene,
        cameraRef.current,
        viewportLayoutRef.current,
        containerRef.current?.clientWidth || 0,
        containerRef.current?.clientHeight || 0,
        currentModelRef.current,
        viewportCameraCacheRef.current
      );
    };
    animate();

    const handleResize = () => {
      if (!containerRef.current) return;
      const activeCamera = cameraRef.current;
      const width = containerRef.current.clientWidth;
      const height = containerRef.current.clientHeight;
      if (!activeCamera || height <= 0) return;
      const aspect = width / height;
      if (activeCamera.isPerspectiveCamera) {
        activeCamera.aspect = aspect;
      } else {
        const halfHeight = (activeCamera.top - activeCamera.bottom) / 2;
        activeCamera.left = -halfHeight * aspect;
        activeCamera.right = halfHeight * aspect;
      }
      activeCamera.updateProjectionMatrix();
      renderer.setSize(width, height);
    };
    window.addEventListener('resize', handleResize);

    // Responsive ResizeObserver on 3D canvas container
    let resizeObserver = null;
    if (typeof ResizeObserver !== 'undefined' && containerRef.current) {
      resizeObserver = new ResizeObserver(() => {
        requestAnimationFrame(handleResize);
      });
      resizeObserver.observe(containerRef.current);
    }

    setSceneReady(true);

    return () => {
      window.removeEventListener('resize', handleResize);
      if (resizeObserver) resizeObserver.disconnect();
      document.removeEventListener('keydown', handleFlyKeyDown);
      document.removeEventListener('keyup', handleFlyKeyUp);
      document.removeEventListener('mousemove', handleFlyMouseMove);
      document.removeEventListener('pointerlockchange', handlePointerLockChange);
      if (document.pointerLockElement === canvas) document.exitPointerLock();
      if (animationFrameRef.current) {
        cancelAnimationFrame(animationFrameRef.current);
      }
      controlsRef.current?.dispose();
      controlsRef.current = null;
    };
  }, []);

  useEffect(() => {
    if (models.length === 0) {
      setSceneReady(false);
      return undefined;
    }

    let cleanup;
    const timer = setTimeout(() => {
      if (containerRef.current) {
        cleanup = initScene();
      }
    }, 100);

    return () => {
      clearTimeout(timer);
      if (cleanup) cleanup();
      if (animationFrameRef.current) {
        cancelAnimationFrame(animationFrameRef.current);
        animationFrameRef.current = null;
      }
      if (rendererRef.current) {
        rendererRef.current.dispose();
        rendererRef.current.domElement.remove();
        rendererRef.current = null;
      }
      sceneRef.current = null;
      cameraRef.current = null;
      lightRefs.current = {};
    };
  }, [initScene, models.length]);

  // Update light position based on angle
  useEffect(() => {
    if (!sceneRef.current || !lightRefs.current['light1']) return;
    updateLightPosition(lightAngle, lightRefs, lightVisualization, currentModelRef);
  }, [lightAngle, lightVisualization]);

  // Update lights when settings change
  useEffect(() => {
    if (!sceneRef.current) return;
    updateLights(lights, lightRefs, shadows, groundPlaneRef, rendererRef);
  }, [lights, shadows]);

  // Update material when props change
  useEffect(() => {
    updateMaterialProps(
      currentModelRef,
      materialProps,
      shadows,
      lightVisualization,
      litSideColor,
      shadowSideColor
    );
  }, [materialProps, shadows, lightVisualization, litSideColor, shadowSideColor]);

  // Persist models to localStorage whenever they change
  useEffect(() => {
    try {
      localStorage.setItem('converterModels', JSON.stringify(models));
    } catch (error) {
      console.error('Error saving models to localStorage:', error);
    }
  }, [models]);

  // Persist selectedModelIndex to localStorage whenever it changes
  useEffect(() => {
    try {
      localStorage.setItem('converterSelectedIndex', selectedModelIndex.toString());
    } catch (error) {
      console.error('Error saving selected index to localStorage:', error);
    }
  }, [selectedModelIndex]);

  // Load the saved model when component mounts and models exist
  useEffect(() => {
    if (models.length > 0 && sceneReady) {
      const modelToLoad = models[selectedModelIndex];
      if (modelToLoad && modelToLoad.model_id) {
        loadModel(
          `${API_BASE_URL}/view/${modelToLoad.model_id}`,
          (error) => {
            console.warn('Saved model could not be loaded from backend, resetting view:', error);
            handleResetHelper(
              setModels,
              setSelectedModelIndex,
              setProgress,
              setQueuedFiles,
              currentModelRef,
              sceneRef,
              null
            );
          }
        );
      }
    }
  }, [sceneReady]); // Only run when scene is ready

  // Load model
  const loadModel = useCallback((modelUrl, onErrorCallback = null) => {
    if (!sceneRef.current || !sceneReady) {
      setTimeout(() => loadModel(modelUrl, onErrorCallback), 500);
      return;
    }

    setVisualStyle('shaded');
    setLightVisualization(false);

    loadModelHelper(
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
      'shaded',
      onErrorCallback
    );
  }, [sceneReady, materialProps, lightVisualization, litSideColor, shadowSideColor, shadows, visualStyle]);

  // Add files to queue
  const addFilesToQueue = (newFiles) => {
    addFilesToQueueHelper(newFiles, queuedFiles, setQueuedFiles);
  };

  // Handle file input change
  const handleFileInputChange = (e) => {
    handleFileInputChangeHelper(e, queuedFiles, setQueuedFiles);
  };

  // Handle drag and drop
  const uploadProps = getUploadProps(queuedFiles, setQueuedFiles);

  // Remove file from queue
  const removeFileFromQueue = (index) => {
    removeFileFromQueueHelper(index, setQueuedFiles);
  };

  // Clear all queued files
  const clearQueue = () => {
    clearQueueHelper(setQueuedFiles);
  };

  // Convert queued files
  const handleConvertFiles = async () => {
    await handleConvertFilesHelper(
      queuedFiles,
      setUploading,
      setConverting,
      setProgress,
      setModels,
      setSelectedModelIndex,
      setQueuedFiles,
      loadModel,
      () => setLightAngle(0) // Reset light angle to 0 on new upload
    );
  };

  const handleDownload = () => {
    handleDownloadHelper(models, selectedModelIndex);
  };

  const handleSelectModel = (index) => {
    handleSelectModelHelper(index, setSelectedModelIndex, models, loadModel);
  };

  const handleReset = () => {
    handleResetHelper(
      setModels,
      setSelectedModelIndex,
      setProgress,
      setQueuedFiles,
      currentModelRef,
      sceneRef
    );
    resetView();
  };

  const handleCubeClick = (face) => {
    handleCubeClickHelper(face, cameraRef, controlsRef, currentModelRef);
  };

  const handleHomeClick = () => {
    goToHomeView(cameraRef, controlsRef, currentModelRef);
  };

  const handleViewStep = (direction) => {
    stepCameraView(direction, cameraRef, controlsRef, currentModelRef);
  };

  const handleOrthographicView = (view) => {
    setViewportLayout('single');
    handleCubeClick(view);
  };

  const handleIsometricView = (view) => {
    const viewFaces = {
      sw: 'top_front_left',
      se: 'top_front_right',
      nw: 'top_back_left',
      ne: 'top_back_right',
    };
    setViewportLayout('single');
    handleCubeClick(viewFaces[view]);
  };

  const handleNavigationModeChange = (mode) => {
    setCameraNavigationMode(mode, cameraRef, rendererRef, controlsRef);
    if (flyStateRef.current.active && controlsRef.current) controlsRef.current.enabled = false;
    setNavigationMode(mode);
  };

  const handleProjectionModeChange = (mode) => {
    setCameraProjectionMode(mode, cameraRef, rendererRef, controlsRef, navigationMode);
    if (flyStateRef.current.active && controlsRef.current) controlsRef.current.enabled = false;
    setProjectionMode(mode);
  };

  const handleThemeChange = (theme) => {
    setSelectedTheme(theme.id);
    const updatedLights = [
      { ...lights[0], color: theme.keyColor, intensity: 2.5 },
      { ...lights[1], color: theme.fillColor, intensity: 0.4 },
      { ...lights[2], color: theme.rimColor, intensity: 0.6 },
    ];
    setLights(updatedLights);
  };

  const updateLight = (lightId, property, value) => {
    setLights(prev => prev.map(light => 
      light.id === lightId ? { ...light, [property]: value } : light
    ));
  };

  const handleRevolveAxisChange = (axis) => {
    const axisVectors = {
      X: { x: 1, y: 0, z: 0 },
      Y: { x: 0, y: 1, z: 0 },
      Z: { x: 0, y: 0, z: 1 },
    };
    setRevolveAxis(axis);
    if (axisVectors[axis]) setRotationAxisVector(axisVectors[axis]);
  };

  const handleApplyRotationSettings = ({ axisVector, speed, centerOfExtents: useExtentCenter }) => {
    setRotationAxisVector(axisVector);
    setRevolveSpeed(speed);
    setCenterOfExtents(useExtentCenter);

    const components = [axisVector.x, axisVector.y, axisVector.z];
    const dominantIndex = components.reduce((bestIndex, component, index) => (
      Math.abs(component) > Math.abs(components[bestIndex]) ? index : bestIndex
    ), 0);
    const isCardinalAxis = components.every((component, index) => (
      index === dominantIndex || Math.abs(component) < 1e-8
    ));
    setRevolveAxis(isCardinalAxis ? ['X', 'Y', 'Z'][dominantIndex] : 'custom');

    if (useExtentCenter && currentModelRef.current && cameraRef.current && controlsRef.current) {
      const bounds = new THREE.Box3().setFromObject(currentModelRef.current);
      if (!bounds.isEmpty()) {
        const center = bounds.getCenter(new THREE.Vector3());
        const cameraOffset = cameraRef.current.position.clone().sub(controlsRef.current.target);
        controlsRef.current.target.copy(center);
        cameraRef.current.position.copy(center).add(cameraOffset);
        controlsRef.current.update();
      }
    }
  };

  const handleToggleFlyMode = () => {
    const nextActive = !flyStateRef.current.active;
    flyStateRef.current.active = nextActive;
    flyStateRef.current.keys.clear();
    setIsFlyMode(nextActive);
    if (controlsRef.current) controlsRef.current.enabled = !nextActive;

    if (nextActive) {
      rendererRef.current?.domElement.requestPointerLock?.();
    } else if (document.pointerLockElement) {
      document.exitPointerLock();
    }
  };

  const handleApplyFlySettings = ({ step, sensitivity, axisMode, axisVector }) => {
    setFlyStep(step);
    setFlySensitivity(sensitivity);
    setFlyAxisMode(axisMode);
    setFlyAxisVector(axisVector);
  };

  const handleZoomIn = () => {
    zoomCameraByStep(cameraRef, controlsRef, 'in');
  };

  const handleZoomOut = () => {
    zoomCameraByStep(cameraRef, controlsRef, 'out');
  };

  useEffect(() => {
    revolveStateRef.current = {
      isRevolving,
      axis: revolveAxis,
      axisVector: rotationAxisVector,
      speed: revolveSpeed,
    };
  }, [isRevolving, revolveAxis, rotationAxisVector, revolveSpeed]);

  useEffect(() => {
    flyStateRef.current.step = flyStep;
    flyStateRef.current.sensitivity = flySensitivity;
    flyStateRef.current.axisMode = flyAxisMode;
    flyStateRef.current.axisVector = flyAxisVector;
  }, [flyStep, flySensitivity, flyAxisMode, flyAxisVector]);

  useEffect(() => {
    if (!currentModelRef.current) return;
    applyVisualStyle(currentModelRef.current, visualStyle);
  }, [visualStyle]);

  const resetView = useCallback(() => {
    setIsRevolving(false);
    revolveStateRef.current = {
      isRevolving: false,
      axis: revolveAxis,
      axisVector: rotationAxisVector,
      speed: revolveSpeed,
    };

    if (currentModelRef.current) {
      currentModelRef.current.rotation.set(0, 0, 0);
    }

    goToHomeView(cameraRef, controlsRef, currentModelRef);
  }, [revolveAxis, revolveSpeed, rotationAxisVector]);

  const handleRotationStart = useCallback((e) => {
    e.preventDefault();
    const circle = e.currentTarget;
    const rect = circle.getBoundingClientRect();
    const centerX = rect.left + rect.width / 2;
    const centerY = rect.top + rect.height / 2;
    
    let lastX = e.clientX;
    let lastY = e.clientY;
    let currentAngle = lightAngle;
    
    // Calculate initial angle from center
    const getAngleFromCenter = (clientX, clientY) => {
      const dx = clientX - centerX;
      const dy = clientY - centerY;
      return Math.atan2(dx, dy) * (180 / Math.PI);
    };
    
    let lastMouseAngle = getAngleFromCenter(e.clientX, e.clientY);

    const handleRotationMove = (moveEvent) => {
      moveEvent.preventDefault();
      
      const currentMouseAngle = getAngleFromCenter(moveEvent.clientX, moveEvent.clientY);
      
      // Calculate the angle difference (delta)
      let angleDelta = currentMouseAngle - lastMouseAngle;
      
      // Handle wrap-around (crossing 0/360 boundary)
      if (angleDelta > 180) {
        angleDelta -= 360;
      } else if (angleDelta < -180) {
        angleDelta += 360;
      }
      
      // Update the current angle by the delta
      currentAngle = (currentAngle + angleDelta + 360) % 360;
      
      // Update state
      setLightAngle(Math.round(currentAngle));
      
      // Store current mouse angle for next movement
      lastMouseAngle = currentMouseAngle;
    };

    const handleRotationEnd = () => {
      document.removeEventListener('mousemove', handleRotationMove);
      document.removeEventListener('mouseup', handleRotationEnd);
    };

    document.addEventListener('mousemove', handleRotationMove);
    document.addEventListener('mouseup', handleRotationEnd);
  }, [lightAngle]);

  return (
    <Layout className="converter-shell" style={{ height: '100%', background: 'linear-gradient(135deg, #1e293b 0%, #334155 100%)' }}>
      <Content className="converter-content" style={{ display: 'flex', background: '#f5f5f5', overflow: 'hidden', height: '100%', position: 'relative' }}>
        <div
          className="viewer-column"
          style={{
            flex: isPanelCollapsed ? '1 1 100%' : 1,
            width: isPanelCollapsed ? '100%' : 'auto',
            display: 'flex',
            flexDirection: 'column',
            background: '#f5f5f5',
            position: 'relative',
            overflow: 'hidden',
            transition: 'all 0.2s ease-in-out'
          }}
        >
          <div className="viewer-surface" style={{ flex: 1, position: 'relative', background: '#2a2a2a', overflow: 'hidden', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div ref={containerRef} style={{ width: '100%', height: '100%', position: 'absolute', top: 0, left: 0, display: 'flex', alignItems: 'center', justifyContent: 'center' }} />

            {/* Collapsed Pull Tab to Expand Lighting & Material section */}
            {models.length > 0 && isPanelCollapsed && (
              <div
                onClick={handleRestorePanel}
                title="Expand Lighting & Material section"
                style={{
                  position: 'absolute',
                  right: 0,
                  top: '50%',
                  transform: 'translateY(-50%)',
                  zIndex: 100,
                  background: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)',
                  color: '#ffffff',
                  padding: '14px 7px',
                  borderTopLeftRadius: 8,
                  borderBottomLeftRadius: 8,
                  cursor: 'pointer',
                  boxShadow: '-4px 0 16px rgba(0, 0, 0, 0.45)',
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  gap: 8,
                  fontSize: 12,
                  fontWeight: 700,
                  writingMode: 'vertical-rl',
                  textOrientation: 'mixed',
                  userSelect: 'none'
                }}
              >
                <LeftOutlined style={{ fontSize: 13 }} />
                <span>Lighting & Material</span>
              </div>
            )}

            {models.length === 0 && (
              <UploadSection
                fileInputRef={fileInputRef}
                uploading={uploading}
                converting={converting}
                queuedFiles={queuedFiles}
                progress={progress}
                uploadProps={uploadProps}
                handleFileInputChange={handleFileInputChange}
                clearQueue={clearQueue}
                removeFileFromQueue={removeFileFromQueue}
                handleConvertFiles={handleConvertFiles}
              />
            )}

            {models.length > 0 && (
              <ViewerSection
                handleCubeClick={handleCubeClick}
                handleHomeClick={handleHomeClick}
                handleViewStep={handleViewStep}
                viewportLayout={viewportLayout}
                cameraRef={cameraRef}
                controlsRef={controlsRef}
              />
            )}

          </div>
        </div>

        {/* Interactive Resizing Splitter between 3D View and Lighting & Material */}
        {models.length > 0 && !isPanelCollapsed && (
          <div
            onMouseDown={handleSplitterMouseDown}
            title="Drag left/right to resize 3D image and Lighting & Material section. Double-click to reset."
            onDoubleClick={() => {
              setPanelWidth(460);
              setIsPanelExpanded(false);
            }}
            style={{
              width: 8,
              cursor: 'col-resize',
              background: isDraggingSplitter ? '#0284c7' : '#e2e8f0',
              borderLeft: '1px solid #cbd5e1',
              borderRight: '1px solid #cbd5e1',
              position: 'relative',
              zIndex: 20,
              flexShrink: 0,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              userSelect: 'none',
              transition: isDraggingSplitter ? 'none' : 'background 0.2s'
            }}
          >
            <div
              style={{
                width: 2,
                height: 32,
                borderRadius: 2,
                background: isDraggingSplitter ? '#ffffff' : '#94a3b8'
              }}
            />
          </div>
        )}

        {models.length > 0 && (
          <div
            className="control-panel-wrapper"
            style={{
              display: isPanelCollapsed ? 'none' : 'flex',
              width: isPanelExpanded ? 640 : panelWidth,
              maxWidth: '85vw',
              minWidth: 300,
              height: '100%',
              flexShrink: 0,
              transition: isDraggingSplitter ? 'none' : 'width 0.2s ease'
            }}
          >
            <ControlPanel
              isPanelExpanded={isPanelExpanded}
              onTogglePanelExpand={handleTogglePanelExpand}
              onCollapsePanel={handleCollapsePanel}
              models={models}
              selectedModelIndex={selectedModelIndex}
              viewerToolbar={(
                <ViewerToolbar
                  onSelectOrthographicView={handleOrthographicView}
                  onSelectIsometricView={handleIsometricView}
                  onViewportLayoutChange={setViewportLayout}
                  navigationMode={navigationMode}
                  onNavigationModeChange={handleNavigationModeChange}
                  projectionMode={projectionMode}
                  onProjectionModeChange={handleProjectionModeChange}
                />
              )}
              lightVisualization={lightVisualization}
              litSideColor={litSideColor}
              shadowSideColor={shadowSideColor}
              lightAngle={lightAngle}
              selectedTheme={selectedTheme}
              lights={lights}
              materialProps={materialProps}
              shadows={shadows}
              visualStyle={visualStyle}
              setVisualStyle={setVisualStyle}
              isRevolving={isRevolving}
              setIsRevolving={setIsRevolving}
              revolveAxis={revolveAxis}
              onRevolveAxisChange={handleRevolveAxisChange}
              revolveSpeed={revolveSpeed}
              setRevolveSpeed={setRevolveSpeed}
              rotationAxisVector={rotationAxisVector}
              centerOfExtents={centerOfExtents}
              onApplyRotationSettings={handleApplyRotationSettings}
              isFlyMode={isFlyMode}
              onToggleFlyMode={handleToggleFlyMode}
              flyStep={flyStep}
              flySensitivity={flySensitivity}
              flyAxisMode={flyAxisMode}
              flyAxisVector={flyAxisVector}
              onApplyFlySettings={handleApplyFlySettings}
              handleSelectModel={handleSelectModel}
              setLightVisualization={setLightVisualization}
              setLitSideColor={setLitSideColor}
              setShadowSideColor={setShadowSideColor}
              handleRotationStart={handleRotationStart}
              setLightAngle={setLightAngle}
              handleThemeChange={handleThemeChange}
              updateLight={updateLight}
              setMaterialProps={setMaterialProps}
              setShadows={setShadows}
              handleDownload={handleDownload}
              handleReset={handleReset}
              resetView={resetView}
              handleZoomIn={handleZoomIn}
              handleZoomOut={handleZoomOut}
            />
          </div>
        )}
      </Content>
    </Layout>
  );
};

export default Converter;