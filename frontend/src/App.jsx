import React, { useState, useEffect } from 'react';
import Converter from './components/Converter';
import SoftwareLicenseGate from './components/SoftwareLicenseGate';
import { API_BASE_URL } from './components/FileHandlers';
import iconImage from './assets/icon.png';
import './App.css';

function App() {
  const [checkingAuth, setCheckingAuth] = useState(true);
  const [isLicensed, setIsLicensed] = useState(false);
  const [licenseData, setLicenseData] = useState(null);
  const [hasLoggedIn, setHasLoggedIn] = useState(false);

  useEffect(() => {
    document.title = '3D Model Viewer';
  }, []);

  // Check active license status in PostgreSQL LMS_schema / local storage BEFORE rendering 3D Viewer
  useEffect(() => {
    let cancelled = false;
    const statusUrls = [...new Set([
      'http://127.0.0.1:5000/api/licenses/status',
      `${API_BASE_URL}/api/licenses/status`,
      `${API_BASE_URL}/api/license/status`,
      'http://localhost:5000/api/licenses/status'
    ])];

    const checkLicenseFromDb = async (attempt = 0) => {
      let json = null;
      for (const url of statusUrls) {
        try {
          const controller = new AbortController();
          const timer = setTimeout(() => controller.abort(), 1500);
          const res = await fetch(url, { signal: controller.signal });
          clearTimeout(timer);
          if (res.ok) {
            json = await res.json();
            if (json && (json.is_unlocked !== undefined || json.status)) {
              break;
            }
          }
        } catch (err) {
          // Try next endpoint / retry while sidecar boots
        }
      }

      if (cancelled) return;

      if (json && json.is_unlocked === true) {
        setLicenseData(json);
        setIsLicensed(true);
        setHasLoggedIn(true);
        setCheckingAuth(false);
        return;
      }

      if (!json && attempt < 25) {
        setTimeout(() => checkLicenseFromDb(attempt + 1), 800);
        return;
      }

      setLicenseData(json || null);
      setIsLicensed(false);
      setHasLoggedIn(false);
      setCheckingAuth(false);
    };

    checkLicenseFromDb(0);
    return () => {
      cancelled = true;
    };
  }, []);

  const handleSwitchLicense = async () => {
    const endpoints = [
      'http://127.0.0.1:5000/api/licenses/deactivate',
      `${API_BASE_URL}/api/licenses/deactivate`,
    ];
    for (const url of endpoints) {
      try {
        await fetch(url, { method: 'POST' });
        break;
      } catch (e) {}
    }
    setLicenseData(null);
    setIsLicensed(false);
    setHasLoggedIn(false);
  };

  // Minimal boot splash while checking PostgreSQL LMS_schema license status
  if (checkingAuth) {
    return (
      <div
        style={{
          height: '100vh',
          width: '100vw',
          background: 'radial-gradient(ellipse at top, #1e293b 0%, #0f172a 60%, #020617 100%)',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          color: '#e2e8f0',
          fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
          gap: 12
        }}
      >
        <img
          src={iconImage}
          alt="3D Model Viewer Logo"
          style={{
            width: 56,
            height: 56,
            borderRadius: 12,
            boxShadow: '0 6px 20px rgba(2, 132, 199, 0.45)',
            objectFit: 'contain'
          }}
        />
        <div style={{ fontSize: 16, fontWeight: 800, color: '#f8fafc', letterSpacing: -0.2 }}>
          3D Model Viewer
        </div>
        <div style={{ fontSize: 13, color: '#94a3b8' }}>
          Verifying license status...
        </div>
      </div>
    );
  }

  // If no active valid license exists in PostgreSQL LMS_schema for this device, show ONLY License Activation / Sign-In
  if (!hasLoggedIn || !isLicensed) {
    return (
      <SoftwareLicenseGate
        standalone={true}
        open={true}
        isGateLocked={!isLicensed}
        initialStatus={licenseData}
        onSignIn={() => {
          setIsLicensed(true);
          setHasLoggedIn(true);
        }}
        onUnlockSuccess={(data) => {
          setLicenseData(data);
          setIsLicensed(true);
          setHasLoggedIn(true);
        }}
      />
    );
  }

  // Direct 3D Model Viewer Workspace (once verified & registered in PostgreSQL LMS_schema)
  return (
    <div className="App" style={{ height: '100vh', width: '100vw', display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
      {/* Sleek Top Header Bar */}
      <div
        style={{
          height: 38,
          background: '#0f172a',
          color: '#f8fafc',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '0 16px',
          borderBottom: '1px solid #1e293b',
          zIndex: 100,
          flexShrink: 0
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <img
            src={iconImage}
            alt="3D Model Viewer Logo"
            style={{
              width: 24,
              height: 24,
              borderRadius: 5,
              boxShadow: '0 2px 6px rgba(2, 132, 199, 0.4)',
              objectFit: 'contain'
            }}
          />
          <span style={{ fontSize: 13, fontWeight: 700, letterSpacing: -0.2 }}>
            3D Model Viewer
          </span>
        </div>
        <button
          type="button"
          onClick={handleSwitchLicense}
          style={{
            background: 'rgba(148, 163, 184, 0.14)',
            border: '1px solid rgba(148, 163, 184, 0.35)',
            color: '#e2e8f0',
            fontSize: 11,
            fontWeight: 600,
            padding: '4px 10px',
            borderRadius: 6,
            cursor: 'pointer'
          }}
        >
          License Authentication
        </button>
      </div>

      {/* 3D Model Viewer Main Viewport */}
      <div style={{ flex: 1, minHeight: 0, position: 'relative' }}>
        <Converter
          licenseInfo={licenseData}
          onRelock={() => {
            setIsLicensed(false);
            setHasLoggedIn(false);
          }}
        />
      </div>
    </div>
  );
}

export default App;
