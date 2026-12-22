import React, { useState, useEffect, useCallback, useRef } from 'react';
import {
  Modal,
  Button,
  Input,
  message,
  Tag,
  Space,
  Row,
  Col,
  Upload,
  Tooltip
} from 'antd';
import {
  SafetyCertificateOutlined,
  CopyOutlined,
  DownloadOutlined,
  SyncOutlined,
  CheckCircleFilled,
  CloseCircleFilled,
  UploadOutlined,
  DesktopOutlined,
  UnlockOutlined,
  UpOutlined
} from '@ant-design/icons';
import { API_BASE_URL } from './FileHandlers';
import iconImage from '../assets/icon.png';

const { TextArea } = Input;

const SoftwareLicenseGate = ({
  open = true,
  standalone = false,
  isGateLocked = true,
  onUnlockSuccess,
  onSignIn,
  onClose,
  initialStatus = null
}) => {
  const initM = initialStatus?.machine_info || {};
  // Machine Parameters State
  const [macAddress, setMacAddress] = useState(initM.MacAddress || '00:00:00:00:00:00');
  const [rawMac, setRawMac] = useState(initM.RawMac || '000000000000');
  const [diskSerial, setDiskSerial] = useState(initM.DiskSerial || '');
  const [motherboardSerial, setMotherboardSerial] = useState(initM.MotherboardSerial || '');
  const [biosSerial, setBiosSerial] = useState(initM.BiosSerial || '');
  const [systemUuid, setSystemUuid] = useState(initM.SystemUuid || '');
  const [fingerprint, setFingerprint] = useState(initM.Sha256Checksum || initM.Fingerprint || '');
  const [fetchingParams, setFetchingParams] = useState(false);

  // License Input State
  const [licenseString, setLicenseString] = useState('');

  // Validation & Activation State
  const [isActivating, setIsActivating] = useState(false);
  const [isCopied, setIsCopied] = useState(false);
  const [activeStatus, setActiveStatus] = useState(initialStatus || {
    is_unlocked: false,
    status: 'INACTIVE',
    message: 'Machine authorization required.'
  });
  const [validationResult, setValidationResult] = useState(null);

  // Scrolling & Section Navigation Refs
  const scrollContainerRef = useRef(null);
  const hardwareRef = useRef(null);
  const licenseKeyRef = useRef(null);
  const resultsRef = useRef(null);
  const [showScrollTop, setShowScrollTop] = useState(false);

  const handleScroll = (e) => {
    if (e.target.scrollTop > 140) {
      setShowScrollTop(true);
    } else {
      setShowScrollTop(false);
    }
  };

  const scrollToTop = () => {
    if (scrollContainerRef.current) {
      scrollContainerRef.current.scrollTo({ top: 0, behavior: 'smooth' });
    }
  };

  // Quick Fetch Helper with generous timeout to accommodate desktop cold start
  const quickFetch = async (url, options = {}, timeoutMs = 4000) => {
    const controller = new AbortController();
    const id = setTimeout(() => controller.abort(), timeoutMs);
    try {
      const res = await fetch(url, { ...options, signal: controller.signal });
      clearTimeout(id);
      return res;
    } catch (err) {
      clearTimeout(id);
      throw err;
    }
  };

  // Fetch Hardware Parameters from Electron API or Backend API with automatic retry
  const fetchMachineParameters = useCallback(async (silent = false, retryCount = 0) => {
    try {
      setFetchingParams(true);

      // 1. First attempt: check Electron direct IPC bridge (fastest, available in desktop app)
      if (typeof window !== 'undefined' && window.electronAPI && typeof window.electronAPI.getMachineParameters === 'function') {
        try {
          const directData = await window.electronAPI.getMachineParameters();
          if (directData && directData.status === 'success' && directData.data) {
            const d = directData.data;
            if (d.MacAddress && d.MacAddress !== '00:00:00:00:00:00') setMacAddress(d.MacAddress);
            if (d.RawMac) setRawMac(d.RawMac);
            if (d.DiskSerial) setDiskSerial(d.DiskSerial);
            if (d.MotherboardSerial) setMotherboardSerial(d.MotherboardSerial);
            if (d.BiosSerial) setBiosSerial(d.BiosSerial);
            if (d.SystemUuid) setSystemUuid(d.SystemUuid);
            if (d.Sha256Checksum || d.Fingerprint) setFingerprint(d.Sha256Checksum || d.Fingerprint);
            if (!silent) {
              message.success('Live hardware parameters fetched from system!');
            }
            setFetchingParams(false);
            return;
          }
        } catch (ipcErr) {
          console.warn('Electron IPC parameters query:', ipcErr);
        }
      }

      // 2. Query Backend API endpoints with generous timeout and cold-boot retries
      let json = null;
      const endpoints = [...new Set([
        `${API_BASE_URL}/api/licenses/parameters`,
        `${API_BASE_URL}/api/license/parameters`,
        'http://127.0.0.1:5000/api/licenses/parameters',
        'http://localhost:5000/api/licenses/parameters'
      ])];
      for (const url of endpoints) {
        try {
          const res = await quickFetch(url, {}, 8000);
          if (res.ok) {
            json = await res.json();
            break;
          }
        } catch (e) { }
      }

      if (json && json.status === 'success' && json.data) {
        const d = json.data;
        setMacAddress(d.MacAddress || '00:00:00:00:00:00');
        setRawMac(d.RawMac || '');
        setDiskSerial(d.DiskSerial || '');
        setMotherboardSerial(d.MotherboardSerial || '');
        setBiosSerial(d.BiosSerial || '');
        setSystemUuid(d.SystemUuid || '');
        setFingerprint(d.Sha256Checksum || d.Fingerprint || '');
        if (!silent) {
          message.success('Live hardware parameters fetched from system!');
        }
      } else {
        if (retryCount < 20) {
          setTimeout(() => {
            fetchMachineParameters(silent, retryCount + 1);
          }, 1200);
          return;
        }
        if (!silent) {
          message.warning('Could not fetch hardware parameters. Click Fetch Parameters to retry.');
        }
      }
    } catch (err) {
      console.error('Failed to fetch hardware parameters:', err);
      if (retryCount < 20) {
        setTimeout(() => {
          fetchMachineParameters(silent, retryCount + 1);
        }, 1200);
        return;
      }
      if (!silent) {
        message.warning('Could not fetch hardware parameters from backend. Using system defaults.');
      }
    } finally {
      setFetchingParams(false);
    }
  }, []);

  // Check Current Active License Status from PostgreSQL LMS_schema
  const checkCurrentLicenseStatus = useCallback(async (retryCount = 0) => {
    try {
      let json = null;
      const endpoints = [...new Set([
        `${API_BASE_URL}/api/licenses/status`,
        `${API_BASE_URL}/api/license/status`,
        'http://127.0.0.1:5000/api/licenses/status',
        'http://localhost:5000/api/licenses/status'
      ])];
      for (const url of endpoints) {
        try {
          const res = await quickFetch(url, {}, 2500);
          if (res.ok) {
            json = await res.json();
            break;
          }
        } catch (e) { }
      }

      if (json && (json.status === 'success' || json.is_unlocked !== undefined)) {
        setActiveStatus(json);

        if (json.machine_info) {
          const m = json.machine_info;
          if (m.MacAddress) setMacAddress(m.MacAddress);
          if (m.RawMac) setRawMac(m.RawMac);
          if (m.SystemUuid) setSystemUuid(m.SystemUuid);
          if (m.MotherboardSerial) setMotherboardSerial(m.MotherboardSerial);
          if (m.BiosSerial) setBiosSerial(m.BiosSerial);
          if (m.DiskSerial) setDiskSerial(m.DiskSerial);
          if (m.Sha256Checksum || m.Fingerprint) setFingerprint(m.Sha256Checksum || m.Fingerprint);
        }

        if (json.license_key && json.is_unlocked) {
          setLicenseString((prev) => prev || json.license_key);
        }

        if (json.details && json.is_unlocked) {
          setValidationResult({
            valid: json.is_unlocked,
            message: json.message,
            details: json.details
          });
        }
      } else if (retryCount < 8) {
        setTimeout(() => {
          checkCurrentLicenseStatus(retryCount + 1);
        }, 1200);
      }
    } catch (err) {
      if (retryCount < 8) {
        setTimeout(() => {
          checkCurrentLicenseStatus(retryCount + 1);
        }, 1200);
      }
    }
  }, []);

  // Initial Load: Only fetch hardware machine parameters so the user can inspect/copy/download them
  useEffect(() => {
    fetchMachineParameters(true);
  }, [fetchMachineParameters]);

  // Copy MAC Address to Clipboard
  const handleCopyMac = () => {
    navigator.clipboard.writeText(macAddress).then(() => {
      setIsCopied(true);
      message.success('MAC Address copied to clipboard!');
      setTimeout(() => setIsCopied(false), 2500);
    }).catch(() => {
      message.error('Failed to copy to clipboard');
    });
  };

  // Download Machine Parameters Text File (Works in Electron and Browser)
  const handleDownloadParameters = async () => {
    try {
      const cleanMac = (rawMac || macAddress.replace(/[:-]/g, '')).toUpperCase();
      const content =
        `==========================================
      HARDWARE MACHINE PARAMETERS         
==========================================
Generated:           ${new Date().toLocaleString()}
MAC Address:         ${macAddress || 'N/A'}
Raw MAC:             ${cleanMac || 'N/A'}
System UUID:         ${systemUuid || 'N/A'}
Motherboard Serial:  ${motherboardSerial || 'N/A'}
BIOS Serial:         ${biosSerial || 'N/A'}
Disk Serials:        ${diskSerial || 'N/A'}
SHA-256 Fingerprint: ${fingerprint || 'N/A'}
==========================================
INSTRUCTIONS:
Send this file, your MAC Address, or SHA-256 Fingerprint to your
system administrator to generate your official license key.
==========================================
`;

      // 1. If running inside Electron desktop app, save directly to Downloads and highlight in Explorer
      let savedViaElectron = false;
      if (typeof window !== 'undefined' && window.electronAPI && typeof window.electronAPI.saveParametersFile === 'function') {
        const res = await window.electronAPI.saveParametersFile({
          rawMac: cleanMac,
          content: content
        });
        if (res && res.success) {
          savedViaElectron = true;
          message.success(`Parameters downloaded to Downloads: ${res.fileName}`);
        }
      }

      // 2. DOM Blob download (Universal fallback for all browsers and webviews)
      const blob = new Blob([content], { type: 'text/plain;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `machine_parameters_${cleanMac || 'host'}.txt`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);

      if (!savedViaElectron) {
        message.success('Hardware parameters file downloaded successfully!');
      }
    } catch (err) {
      console.error('Failed to download parameters:', err);
      message.error('Failed to download parameters file');
    }
  };

  // Copy all hardware parameters to clipboard
  const handleCopyAllParameters = () => {
    const cleanMac = (rawMac || macAddress.replace(/[:-]/g, '')).toUpperCase();
    const content =
      `==========================================
      HARDWARE MACHINE PARAMETERS         
==========================================
MAC Address:         ${macAddress || 'N/A'}
Raw MAC:             ${cleanMac || 'N/A'}
System UUID:         ${systemUuid || 'N/A'}
Motherboard Serial:  ${motherboardSerial || 'N/A'}
BIOS Serial:         ${biosSerial || 'N/A'}
Disk Serials:        ${diskSerial || 'N/A'}
SHA-256 Fingerprint: ${fingerprint || 'N/A'}
==========================================`;
    navigator.clipboard.writeText(content).then(() => {
      message.success('All hardware parameters copied to clipboard!');
    }).catch(() => {
      message.error('Failed to copy parameters to clipboard');
    });
  };

  // Upload License File (.lic / .json / .txt)
  const handleFileUpload = (file) => {
    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        const content = (e.target.result || '').trim();
        setLicenseString(content);
        message.success(`License file "${file.name}" loaded!`);
      } catch (err) {
        message.error('Failed to read license file');
      }
    };
    reader.readAsText(file);
    return false; // Prevent automatic upload
  };

  // Helper to parse license string locally if needed
  const parseLicenseLocally = (keyStr) => {
    try {
      const clean = (keyStr || '').trim();
      let parsed = null;
      if (clean.startsWith('{')) {
        parsed = JSON.parse(clean);
      } else {
        const pad = (4 - (clean.length % 4)) % 4;
        const b64 = clean + '='.repeat(pad);
        const decoded = atob(b64.replace(/-/g, '+').replace(/_/g, '/'));
        parsed = JSON.parse(decoded);
      }
      return parsed;
    } catch (e) {
      return null;
    }
  };

  // Sign In to 3D Model Viewer with user-provided key
  const handleSignInWithKey = async () => {
    const keyToTest = (licenseString || '').trim();

    if (!keyToTest && isUnlocked) {
      message.success('Entering 3D Model Viewer with active verified license...');
      if (onUnlockSuccess) {
        onUnlockSuccess(activeStatus || validationResult || { is_unlocked: true, details });
      } else if (onSignIn) {
        onSignIn();
      }
      return;
    }

    if (!keyToTest) {
      message.warning('Please enter or paste your encrypted license key string to sign in.');
      return;
    }

    try {
      setIsActivating(true);
      let data = null;

      const endpoints = [...new Set([
        `${API_BASE_URL}/api/licenses/activate`,
        `${API_BASE_URL}/api/licenses/verify`,
        `${API_BASE_URL}/api/license/activate`,
        'http://127.0.0.1:5000/api/licenses/activate',
        'http://localhost:5000/api/licenses/activate'
      ])];

      for (const url of endpoints) {
        try {
          const res = await quickFetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ license_key: keyToTest })
          }, 8000);
          if (res) {
            try {
              data = await res.json();
              if (data) break;
            } catch (parseErr) {}
          }
        } catch (err) { }
      }

      if (!data) {
        message.error('Unable to reach license verification service. Please verify application service is active.');
        return;
      }

      if (data && (data.success || data.valid)) {
        message.success('🎉 License verified & registered in PostgreSQL LMS_schema! Opening 3D Model Viewer...');
        const updatedStatus = {
          is_unlocked: true,
          status: 'ACTIVE',
          message: data.message || 'License verified and device registered!',
          db_synced: Boolean(data.db_synced ?? data.details?.db_synced),
          details: data.details
        };
        setActiveStatus(updatedStatus);
        setValidationResult({
          valid: true,
          message: data.message,
          details: data.details
        });
        if (onUnlockSuccess) {
          onUnlockSuccess(updatedStatus);
        } else if (onSignIn) {
          onSignIn();
        }
      } else {
        if (data && data.details) {
          setValidationResult({
            valid: false,
            message: data.message || 'License validation failed.',
            details: data.details
          });
        }
        message.error(data?.message || 'Invalid license key for this machine. Please check the key.');
      }
    } catch (err) {
      console.error('Sign in error:', err);
      message.error('Could not authenticate license key.');
    } finally {
      setIsActivating(false);
    }
  };

  const isUnlocked = activeStatus?.is_unlocked || validationResult?.details?.is_unlocked;
  const details = validationResult?.details || activeStatus?.details;

  // Render Inner Content
  const renderInnerContent = () => (
    <div
      className="license-window-content"
      style={{
        fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
        display: 'flex',
        flexDirection: 'column',
        height: '100%',
        minHeight: 0,
        overflow: 'hidden'
      }}
    >
      <style>{`
        .license-scroll-container::-webkit-scrollbar {
          width: 8px;
        }
        .license-scroll-container::-webkit-scrollbar-track {
          background: #f1f5f9;
          border-radius: 4px;
        }
        .license-scroll-container::-webkit-scrollbar-thumb {
          background: #cbd5e1;
          border-radius: 4px;
          border: 1px solid #f1f5f9;
        }
        .license-scroll-container::-webkit-scrollbar-thumb:hover {
          background: #94a3b8;
        }
        .license-scroll-container {
          scrollbar-width: thin;
          scrollbar-color: #cbd5e1 #f1f5f9;
        }
      `}</style>

      {/* 1. Top Authentication Banner */}
      <div
        style={{
          background: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)',
          padding: '14px 24px',
          color: '#ffffff',
          display: 'flex',
          alignItems: 'center',
          gap: 14,
          flexShrink: 0
        }}
      >
        <SafetyCertificateOutlined style={{ fontSize: 26, color: '#ffffff' }} />
        <div style={{ flex: 1 }}>
          <div style={{ fontSize: 16, fontWeight: 800, letterSpacing: -0.2 }}>
            3D Model Viewer — License Authentication
          </div>
          <div style={{ fontSize: 12, opacity: 0.95, marginTop: 2 }}>
            Please enter your encrypted license key below to authenticate and sign in to 3D Model Viewer.
          </div>
        </div>
      </div>

      {/* Main Scrollable Body */}
      <div
        ref={scrollContainerRef}
        onScroll={handleScroll}
        className="license-scroll-container"
        style={{
          flex: 1,
          minHeight: 0,
          overflowY: 'auto',
          padding: '20px 24px',
          scrollBehavior: 'smooth',
          position: 'relative'
        }}
      >
        <div ref={hardwareRef}>
          {/* 2. Host Machine System MAC Address Header Box */}
          <div
            style={{
              background: '#f8fafc',
              border: '1px solid #e2e8f0',
              borderRadius: 10,
              padding: '14px 18px',
              marginBottom: 16
            }}
          >
            <div
              style={{
                fontSize: 11,
                fontWeight: 700,
                color: '#64748b',
                letterSpacing: 0.5,
                textTransform: 'uppercase',
                marginBottom: 6
              }}
            >
              Host Machine System MAC Address
            </div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 10 }}>
              <span
                style={{
                  fontSize: 20,
                  fontWeight: 800,
                  fontFamily: 'Consolas, monospace',
                  color: '#0f172a',
                  letterSpacing: 1
                }}
              >
                {macAddress}
              </span>
              <Button
                type="primary"
                icon={<CopyOutlined />}
                onClick={handleCopyMac}
                style={{
                  background: isCopied ? '#16a34a' : '#0f172a',
                  borderColor: isCopied ? '#16a34a' : '#0f172a',
                  fontWeight: 600,
                  borderRadius: 6,
                  height: 36
                }}
              >
                {isCopied ? 'Copied!' : 'Copy MAC'}
              </Button>
            </div>
          </div>

          {/* 3. Hardware Parameters Inspection & Download Card */}
          <div
            style={{
              background: '#f8fafc',
              border: '1px solid #cbd5e1',
              borderRadius: 10,
              padding: '14px 18px',
              marginBottom: 16
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12, flexWrap: 'wrap', gap: 8 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <DesktopOutlined style={{ color: '#0284c7', fontSize: 16 }} />
                <span style={{ fontSize: 13, fontWeight: 700, color: '#0f172a' }}>
                  Hardware Machine Parameters
                </span>
                {fetchingParams && (
                  <Tag color="processing" icon={<SyncOutlined spin />}>Fetching...</Tag>
                )}
              </div>
              <Space size={8}>
                <Button
                  size="small"
                  icon={<SyncOutlined spin={fetchingParams} />}
                  onClick={() => fetchMachineParameters(false)}
                  style={{ fontSize: 12, borderRadius: 6, fontWeight: 600 }}
                >
                  Fetch Parameters
                </Button>
                <Button
                  size="small"
                  icon={<CopyOutlined />}
                  onClick={handleCopyAllParameters}
                  style={{ fontSize: 12, borderRadius: 6, fontWeight: 600 }}
                >
                  Copy All
                </Button>
                <Button
                  size="small"
                  type="primary"
                  icon={<DownloadOutlined />}
                  onClick={handleDownloadParameters}
                  style={{
                    fontSize: 12,
                    borderRadius: 6,
                    fontWeight: 700,
                    background: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)',
                    borderColor: '#0284c7',
                    boxShadow: '0 2px 8px rgba(2, 132, 199, 0.3)'
                  }}
                >
                  Download Parameters
                </Button>
              </Space>
            </div>

            <Row gutter={[14, 8]} style={{ fontSize: 11, fontFamily: 'Consolas, monospace' }}>
              <Col span={12}>
                <span style={{ color: '#64748b' }}>System UUID: </span>
                <span style={{ color: '#0f172a', fontWeight: 600 }}>{systemUuid || (fetchingParams ? 'Fetching...' : 'N/A')}</span>
              </Col>
              <Col span={12}>
                <span style={{ color: '#64748b' }}>Motherboard: </span>
                <span style={{ color: '#0f172a', fontWeight: 600 }}>{motherboardSerial || (fetchingParams ? 'Fetching...' : 'N/A')}</span>
              </Col>
              <Col span={12}>
                <span style={{ color: '#64748b' }}>BIOS Serial: </span>
                <span style={{ color: '#0f172a', fontWeight: 600 }}>{biosSerial || (fetchingParams ? 'Fetching...' : 'N/A')}</span>
              </Col>
              <Col span={12}>
                <span style={{ color: '#64748b' }}>Disk Serial: </span>
                <span style={{ color: '#0f172a', fontWeight: 600 }}>{diskSerial || (fetchingParams ? 'Fetching...' : 'N/A')}</span>
              </Col>
              <Col span={24}>
                <span style={{ color: '#64748b' }}>SHA-256 Checksum: </span>
                <span style={{ color: '#0284c7', fontWeight: 700, wordBreak: 'break-all' }}>
                  {fingerprint || (fetchingParams ? 'Computing Checksum...' : 'N/A')}
                </span>
              </Col>
            </Row>
          </div>
        </div>

        <div ref={licenseKeyRef}>
          {/* 4. Validation Warning Banner */}
          {!isUnlocked && validationResult && !validationResult.valid && (
            <div
              style={{
                padding: '10px 14px',
                borderRadius: 8,
                background: '#fffbeb',
                border: '1px solid #fde68a',
                marginBottom: 14,
                fontSize: 12,
                color: '#92400e',
                lineHeight: 1.4
              }}
            >
              <b>⚠️ Validation Warning:</b> {validationResult.message}
            </div>
          )}

          {/* 5. Enter / Paste Encrypted License Key String */}
          <div style={{ marginBottom: 14 }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 6 }}>
              <label style={{ fontSize: 12, fontWeight: 700, color: '#334155' }}>
                Enter / Paste Encrypted License Key String:
              </label>
              <Space>
                {licenseString && (
                  <Button
                    size="small"
                    icon={<CopyOutlined />}
                    onClick={() => {
                      navigator.clipboard.writeText(licenseString);
                      message.success('License key copied to clipboard!');
                    }}
                    style={{ fontSize: 11, borderRadius: 5, fontWeight: 600 }}
                  >
                    Copy Key
                  </Button>
                )}
                <Upload beforeUpload={handleFileUpload} showUploadList={false} accept=".lic,.json,.txt">
                  <Button size="small" icon={<UploadOutlined />} style={{ fontSize: 11, borderRadius: 5 }}>
                    Upload License File
                  </Button>
                </Upload>
              </Space>
            </div>
            <TextArea
              rows={5}
              value={licenseString}
              onChange={(e) => setLicenseString(e.target.value)}
              placeholder="Paste or enter your encrypted license key here..."
              style={{
                fontFamily: 'Consolas, monospace',
                fontSize: 12,
                borderRadius: 8,
                borderColor: '#cbd5e1',
                lineHeight: 1.45,
                background: '#ffffff',
                color: '#0f172a'
              }}
            />
          </div>
        </div>

        {/* 6. Primary Action: Sign In to 3D Model Viewer with entered key */}
        <div style={{ marginBottom: 16 }}>
          <Button
            type="primary"
            size="large"
            icon={<UnlockOutlined style={{ fontSize: 18 }} />}
            loading={isActivating}
            onClick={handleSignInWithKey}
            style={{
              width: '100%',
              height: 48,
              background: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)',
              borderColor: '#0284c7',
              borderRadius: 8,
              fontWeight: 800,
              fontSize: 16,
              boxShadow: '0 4px 16px rgba(2, 132, 199, 0.35)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 8
            }}
          >
            Sign In to 3D Model Viewer ➔
          </Button>
        </div>

        {/* 7. Decrypted License Verification Results Card */}
        <div
          ref={resultsRef}
          style={{
            border: '1px solid #e2e8f0',
            borderRadius: 10,
            padding: '14px 18px',
            background: '#ffffff',
            marginBottom: 8
          }}
        >
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              paddingBottom: 10,
              borderBottom: '1px solid #f1f5f9',
              marginBottom: 10
            }}
          >
            <span style={{ fontSize: 13, fontWeight: 700, color: '#0f172a' }}>
              Decrypted License Verification Results
            </span>
            <Tag
              color={isUnlocked ? 'success' : validationResult ? 'error' : 'default'}
              style={{ fontWeight: 800, padding: '2px 10px', fontSize: 11, borderRadius: 12 }}
            >
              {isUnlocked ? 'VALID & UNLOCKED' : validationResult ? 'VALIDATION FAILED' : 'AWAITING KEY'}
            </Tag>
          </div>

          <Row gutter={[12, 8]} style={{ fontSize: 12 }}>
            <Col span={8} style={{ color: '#64748b' }}>Customer / Company</Col>
            <Col span={16} style={{ fontWeight: 600, color: '#0f172a' }}>
              {details?.company_name || (validationResult || isUnlocked ? 'N/A' : '—')}
            </Col>

            <Col span={8} style={{ color: '#64748b' }}>Registered Host / MAC</Col>
            <Col span={16}>
              <span style={{ fontWeight: 600, fontFamily: 'Consolas, monospace', color: '#0f172a' }}>
                {details?.registered_mac || details?.target_mac || (validationResult || isUnlocked ? 'N/A' : '—')}{' '}
              </span>
              {details?.device_registered || details?.target_mac_match || isUnlocked ? (
                <Tag color="success" style={{ fontSize: 10, fontWeight: 700 }}>
                  {details?.db_synced
                    ? 'Registered in PostgreSQL LMS_schema ✅'
                    : details?.portable
                      ? 'Portable Host Authorized ✅'
                      : 'Host Authorized ✅'}
                </Tag>
              ) : details?.target_mac && details.target_mac !== 'N/A' ? (
                <Tag color="error" style={{ fontSize: 10, fontWeight: 700 }}>Unauthorized ❌</Tag>
              ) : null}
            </Col>

            <Col span={8} style={{ color: '#64748b' }}>Issued Date</Col>
            <Col span={16} style={{ fontWeight: 500, color: '#334155' }}>
              {details?.issued_date || (validationResult || isUnlocked ? 'N/A' : '—')}
            </Col>

            <Col span={8} style={{ color: '#64748b' }}>Expiration Date</Col>
            <Col span={16} style={{ fontWeight: 600, color: '#0f172a' }}>
              {details?.expiry ? (
                <span>{details.expiry}</span>
              ) : validationResult || isUnlocked ? (
                'Perpetual (No Expiration)'
              ) : (
                '—'
              )}
            </Col>

            <Col span={8} style={{ color: '#64748b' }}>Signature</Col>
            <Col span={16}>
              {details?.signature_valid || isUnlocked ? (
                <span style={{ color: '#16a34a', fontWeight: 700 }}>
                  <CheckCircleFilled /> {details?.signature_algorithm ? `${details.signature_algorithm} Signature Verified` : 'Cryptographic Signature Verified'}
                </span>
              ) : validationResult ? (
                <span style={{ color: '#dc2626', fontWeight: 600 }}>
                  <CloseCircleFilled /> Invalid / Tampered Signature
                </span>
              ) : (
                <span style={{ color: '#64748b', fontWeight: 500 }}>
                  Awaiting license entry
                </span>
              )}
            </Col>

            <Col span={8} style={{ color: '#64748b' }}>SHA-256 Host/Device Registration</Col>
            <Col span={16}>
              {details?.fingerprint_match || details?.device_registered || isUnlocked ? (
                <span style={{ color: '#16a34a', fontWeight: 700 }}>
                  <CheckCircleFilled /> Verified &amp; Registered
                  {details?.seat_limit ? ` (Seat ${details.active_seats || 1}/${details.seat_limit})` : ''}
                </span>
              ) : validationResult ? (
                <span style={{ color: '#dc2626', fontWeight: 600 }}>
                  <CloseCircleFilled /> Device Registration Failed
                </span>
              ) : (
                <span style={{ color: '#64748b', fontWeight: 500 }}>
                  Awaiting license entry
                </span>
              )}
            </Col>
          </Row>
        </div>

        {/* Floating Scroll to Top Button */}
        {showScrollTop && (
          <Tooltip title="Scroll to Top" placement="left">
            <Button
              type="primary"
              shape="circle"
              icon={<UpOutlined />}
              onClick={scrollToTop}
              style={{
                position: 'sticky',
                bottom: 16,
                left: '100%',
                float: 'right',
                zIndex: 50,
                boxShadow: '0 4px 14px rgba(15, 23, 42, 0.3)',
                background: '#0f172a',
                borderColor: '#0f172a'
              }}
            />
          </Tooltip>
        )}
      </div>
    </div>
  );

  // If in Standalone Mode: render full-screen window directly (no Modal container)
  if (standalone) {
    return (
      <div
        className="license-window-overlay"
        style={{
          height: '100vh',
          width: '100vw',
          background: 'radial-gradient(ellipse at top, #1e293b 0%, #0f172a 60%, #020617 100%)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          padding: '20px 16px',
          boxSizing: 'border-box',
          overflowY: 'auto'
        }}
      >
        <div
          className="license-window-card"
          style={{
            width: '100%',
            maxWidth: 740,
            height: 'min(92vh, 900px)',
            maxHeight: 'calc(100vh - 40px)',
            background: '#ffffff',
            borderRadius: 14,
            boxShadow: '0 25px 60px -15px rgba(0, 0, 0, 0.9), 0 0 0 1px rgba(255, 255, 255, 0.1)',
            overflow: 'hidden',
            display: 'flex',
            flexDirection: 'column',
            margin: 'auto'
          }}
        >
          {/* Authentic Desktop Window Title Bar */}
          <div
            style={{
              background: '#0f172a',
              color: '#f8fafc',
              padding: '12px 20px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              borderBottom: '1px solid #1e293b',
              flexShrink: 0
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <img
                src={iconImage}
                alt="3D Model Viewer Logo"
                style={{
                  width: 26,
                  height: 26,
                  borderRadius: 6,
                  boxShadow: '0 2px 6px rgba(2, 132, 199, 0.35)',
                  objectFit: 'contain'
                }}
              />
              <span style={{ fontSize: 14, fontWeight: 700, letterSpacing: -0.2 }}>
                3D Model Viewer — License Authentication &amp; Sign In
              </span>
            </div>
          </div>

          <div style={{ flex: 1, minHeight: 0, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
            {renderInnerContent()}
          </div>
        </div>
      </div>
    );
  }

  // Modal Mode (for when user opens license window inside viewer)
  return (
    <Modal
      open={open}
      footer={null}
      closable={!isGateLocked}
      maskClosable={!isGateLocked}
      onCancel={onClose}
      width={740}
      centered
      styles={{
        body: {
          padding: 0,
          height: 'min(85vh, 860px)',
          maxHeight: '85vh',
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden',
          borderRadius: 14
        }
      }}
    >
      <div style={{ height: '100%', display: 'flex', flexDirection: 'column', overflow: 'hidden', borderRadius: 14 }}>
        {renderInnerContent()}
      </div>
    </Modal>
  );
};

export default SoftwareLicenseGate;
