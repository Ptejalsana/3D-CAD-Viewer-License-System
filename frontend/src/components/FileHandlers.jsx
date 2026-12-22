import { message } from 'antd';

const getApiBaseUrl = () => {
  const envUrl = import.meta.env.VITE_API_BASE_URL;

  if (envUrl) {
    return envUrl.replace(/\/$/, '');
  }

  if (typeof window !== 'undefined') {
    const { protocol, hostname, port } = window.location;

    // Electron (file://) or Tauri (tauri:// / http://tauri.localhost) desktop application
    if (
      protocol === 'file:'
      || protocol === 'tauri:'
      || !hostname
      || hostname === 'tauri.localhost'
      || hostname.endsWith('.localhost')
    ) {
      return 'http://127.0.0.1:5000';
    }

    const isLocal = hostname === 'localhost' || hostname === '127.0.0.1';
    if (isLocal) {
      return 'http://127.0.0.1:5000';
    }

    return `${protocol}//${hostname}${port ? `:${port}` : ''}`;
  }

  return 'http://127.0.0.1:5000';
};

const API_BASE_URL = getApiBaseUrl();

// Validate file type
export const isValidFileType = (fileName) => {
  return /\.(igs|iges|step|stp|stl|dxf|obj|wrl|3mf|ply|fbx|dae)$/i.test(fileName);
};

// Validate file size (max 500MB)
export const isValidFileSize = (fileSize) => {
  return fileSize / 1024 / 1024 < 500;
};

// Add files to queue with validation
export const addFilesToQueue = (newFiles, queuedFiles, setQueuedFiles) => {
  const validFiles = [];
  for (const file of newFiles) {
    const isValid = isValidFileType(file.name);
    if (!isValid) {
      message.error(`Invalid file type: ${file.name}`);
      continue;
    }
    const isLt500M = isValidFileSize(file.size);
    if (!isLt500M) {
      message.error(`File too large: ${file.name} (max 500MB)`);
      continue;
    }
    // Check for duplicates
    const isDuplicate = queuedFiles.some(f => f.name === file.name && f.size === file.size);
    if (isDuplicate) {
      message.warning(`File already added: ${file.name}`);
      continue;
    }
    validFiles.push(file);
  }
  
  if (validFiles.length > 0) {
    setQueuedFiles(prev => [...prev, ...validFiles]);
    message.success(`Added ${validFiles.length} file(s) to queue`);
  }
};

// Handle file input change
export const handleFileInputChange = (e, queuedFiles, setQueuedFiles) => {
  const files = Array.from(e.target.files);
  if (files.length > 0) {
    addFilesToQueue(files, queuedFiles, setQueuedFiles);
  }
  // Reset input so same files can be selected again
  e.target.value = '';
};

// Remove file from queue
export const removeFileFromQueue = (index, setQueuedFiles) => {
  setQueuedFiles(prev => prev.filter((_, i) => i !== index));
  message.info('File removed from queue');
};

// Clear all queued files
export const clearQueue = (setQueuedFiles) => {
  setQueuedFiles([]);
};

// Upload props for Ant Design Dragger
export const getUploadProps = (queuedFiles, setQueuedFiles) => {
  return {
    name: 'files',
    multiple: true,
    accept: '.igs,.iges,.step,.stp,.stl,.dxf,.obj,.wrl,.3mf,.ply,.fbx,.dae',
    beforeUpload: (file, fileList) => {
      // Collect all files and add to queue
      if (fileList[fileList.length - 1] === file) {
        // This is the last file, add all to queue
        addFilesToQueue(fileList, queuedFiles, setQueuedFiles);
      }
      return false; // Prevent automatic upload
    },
    showUploadList: false,
  };
};

// Convert queued files
export const handleConvertFiles = async (
  queuedFiles,
  setUploading,
  setConverting,
  setProgress,
  setModels,
  setSelectedModelIndex,
  setQueuedFiles,
  loadModel,
  resetLightAngle
) => {
  if (queuedFiles.length === 0) {
    message.warning('No files to convert');
    return;
  }
  
  await handleUpload(
    queuedFiles,
    setUploading,
    setConverting,
    setProgress,
    setModels,
    setSelectedModelIndex,
    setQueuedFiles,
    loadModel,
    resetLightAngle
  );
};

// Handle file upload and conversion
export const handleUpload = async (
  files,
  setUploading,
  setConverting,
  setProgress,
  setModels,
  setSelectedModelIndex,
  setQueuedFiles,
  loadModel,
  resetLightAngle
) => {
  setUploading(true);
  setConverting(true);
  setProgress(0);

  const formData = new FormData();
  files.forEach(file => {
    formData.append('files', file);
  });

  try {
    const progressInterval = setInterval(() => {
      setProgress(p => (p < 90 ? p + 10 : p));
    }, 500);

    const response = await fetch(`${API_BASE_URL}/convert`, {
      method: 'POST',
      body: formData,
    });

    clearInterval(progressInterval);
    setProgress(100);

    const data = await response.json();

    if (response.ok && data.success) {
      const successfulModels = data.results.filter(r => r.success);
      const failedModels = data.results.filter(r => !r.success);
      
      if (successfulModels.length > 0) {
        message.success(`Converted ${successfulModels.length} of ${files.length} file(s)`);
        setModels(successfulModels);
        setSelectedModelIndex(0);
        setQueuedFiles([]); // Clear queue after successful conversion
        
        // Reset light angle to 0 when new files are uploaded
        if (resetLightAngle) {
          resetLightAngle();
        }
        
        setTimeout(() => {
          loadModel(`${API_BASE_URL}/view/${successfulModels[0].model_id}`);
        }, 300);
      }
      
      if (failedModels.length > 0) {
        failedModels.forEach(fm => {
          message.error(`Failed: ${fm.filename} - ${fm.error}`);
        });
      }
    } else {
      const detailedErrors = Array.isArray(data.results)
        ? data.results.filter(r => !r.success && r.error).map(r => `${r.filename}: ${r.error}`).join('; ')
        : '';
      throw new Error(detailedErrors || data.message || data.error || 'Conversion failed');
    }
  } catch (error) {
    console.error('Upload error:', error);
    message.error(`Upload failed: ${error.message}`);
  } finally {
    setUploading(false);
    setConverting(false);
  }
};

// Handle download of converted model
export const handleDownload = (models, selectedModelIndex) => {
  if (models.length > 0 && models[selectedModelIndex]) {
    const model = models[selectedModelIndex];
    window.open(`${API_BASE_URL}/download/${model.model_id}`, '_blank');
    message.success('Download started!');
  }
};

// Handle model selection
export const handleSelectModel = (index, setSelectedModelIndex, models, loadModel) => {
  setSelectedModelIndex(index);
  const model = models[index];
  if (model && model.model_id) {
    loadModel(`${API_BASE_URL}/view/${model.model_id}`);
  }
};

// Handle reset - clear all models and state
export const handleReset = (
  setModels,
  setSelectedModelIndex,
  setProgress,
  setQueuedFiles,
  currentModelRef,
  sceneRef,
  cubeSceneRef = null
) => {
  setModels([]);
  setSelectedModelIndex(0);
  setProgress(0);
  setQueuedFiles([]);
  
  // Clear localStorage
  try {
    localStorage.removeItem('converterModels');
    localStorage.removeItem('converterSelectedIndex');
  } catch (error) {
    console.error('Error clearing localStorage:', error);
  }
  
  if (currentModelRef.current && sceneRef.current) {
    sceneRef.current.remove(currentModelRef.current);
    currentModelRef.current = null;
  }
  if (cubeSceneRef?.current?.renderer) {
    cubeSceneRef.current.renderer.dispose();
    cubeSceneRef.current = null;
  }
};

export { API_BASE_URL };
