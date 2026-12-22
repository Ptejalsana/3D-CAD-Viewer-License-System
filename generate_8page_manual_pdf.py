import os
import sys
import base64
import subprocess
import re

def get_base64_image(file_path):
    if os.path.exists(file_path):
        with open(file_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    return ""

workspace_root = os.path.abspath(os.path.dirname(__file__))
p_viewer_img = os.path.join(workspace_root, "ui_iso_valac.jpg")
if not os.path.exists(p_viewer_img):
    p_viewer_img = r"C:/Users/tejal/.gemini/antigravity/brain/71f7009e-dc11-47b3-a950-6f6717b8e17d/.user_uploaded/media_1793681517752_853c59b8.jpg"

b64_viewer = get_base64_image(p_viewer_img)

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>3D Model Viewer - Client Onboarding & Operator Manual</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 12mm 14mm 12mm 14mm;
    @bottom-right {{
      content: "Page " counter(page) " of 8";
    }}
  }}

  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}

  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: #1e293b;
    background-color: #ffffff;
    line-height: 1.45;
    font-size: 8.8pt;
    margin: 0;
    padding: 0;
  }}

  .page {{
    height: 271mm;
    max-height: 271mm;
    position: relative;
    page-break-after: always;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  .page:last-child {{
    page-break-after: avoid;
  }}

  .page-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1.5px solid #059669;
    padding-bottom: 4px;
    margin-bottom: 8px;
    font-size: 8pt;
    color: #065f46;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }}

  .page-footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-top: 1px solid #e2e8f0;
    padding-top: 4px;
    margin-top: 6px;
    font-size: 7.5pt;
    color: #64748b;
  }}

  h1, h2, h3, h4 {{
    color: #0f172a;
    font-weight: 700;
    margin: 0;
  }}

  h1.section-title {{
    font-size: 14pt;
    color: #065f46;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    gap: 8px;
  }}

  h2.sub-title {{
    font-size: 10.5pt;
    color: #0f172a;
    margin-top: 8px;
    margin-bottom: 4px;
    border-left: 3px solid #10b981;
    padding-left: 6px;
  }}

  p {{
    margin-top: 0;
    margin-bottom: 6px;
    text-align: justify;
  }}

  ul, ol {{
    margin-top: 0;
    margin-bottom: 6px;
    padding-left: 18px;
  }}

  li {{
    margin-bottom: 2px;
  }}

  code {{
    background: #f1f5f9;
    color: #0f766e;
    padding: 1.5px 4px;
    border-radius: 3px;
    font-size: 8pt;
    font-family: Consolas, "Courier New", monospace;
  }}

  pre {{
    background: #0f172a;
    color: #e2e8f0;
    padding: 8px 10px;
    border-radius: 5px;
    font-size: 7.5pt;
    font-family: Consolas, monospace;
    overflow-x: auto;
    margin: 4px 0 6px 0;
  }}

  /* Cover Page */
  .cover-container {{
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 25px 20px 15px 20px;
    border: 3px solid #059669;
    border-radius: 10px;
    background: linear-gradient(180deg, #ffffff 0%, #f0fdf4 100%);
  }}

  .cover-badge {{
    display: inline-block;
    background: #059669;
    color: #ffffff;
    font-size: 8pt;
    font-weight: 700;
    padding: 5px 14px;
    border-radius: 16px;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    margin-bottom: 14px;
  }}

  .cover-logo-box {{
    margin: 0 auto 12px auto;
    width: 76px;
    height: 76px;
    background: linear-gradient(135deg, #0284c7 0%, #059669 100%);
    border-radius: 18px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #ffffff;
    font-size: 32pt;
    font-weight: 800;
    box-shadow: 0 8px 20px rgba(5, 150, 105, 0.25);
  }}

  .cover-title {{
    font-size: 26pt;
    color: #0f172a;
    margin-bottom: 6px;
    letter-spacing: -0.5px;
    font-weight: 800;
    text-align: center;
  }}

  .cover-subtitle {{
    font-size: 13pt;
    color: #059669;
    font-weight: 600;
    margin-bottom: 10px;
    text-align: center;
  }}

  .cover-description {{
    font-size: 9pt;
    color: #475569;
    max-width: 500px;
    margin: 0 auto;
    line-height: 1.5;
    text-align: center;
  }}

  .cover-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 8px;
    margin: 15px 0;
  }}

  .cover-grid-card {{
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-top: 3px solid #059669;
    padding: 10px 8px;
    border-radius: 6px;
    text-align: center;
  }}

  .cover-grid-card strong {{
    display: block;
    font-size: 8.5pt;
    color: #0f172a;
    margin-bottom: 3px;
  }}

  .cover-grid-card p {{
    font-size: 7.5pt;
    color: #64748b;
    margin: 0;
    text-align: center;
  }}

  .cover-bottom-bar {{
    background: #0f172a;
    color: #f8fafc;
    padding: 12px 16px;
    border-radius: 6px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 8pt;
  }}

  .cover-bottom-bar div span {{
    color: #94a3b8;
    display: block;
    font-size: 7pt;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }}

  /* Step Boxes */
  .step-box {{
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 8px 10px;
    margin-bottom: 6px;
    display: flex;
    gap: 10px;
    align-items: flex-start;
  }}

  .step-pill {{
    background: #10b981;
    color: #ffffff;
    font-weight: 700;
    font-size: 8pt;
    padding: 2px 7px;
    border-radius: 4px;
    flex-shrink: 0;
    margin-top: 1px;
  }}

  .step-body {{
    flex: 1;
  }}

  .step-body h3 {{
    margin: 0 0 2px 0;
    font-size: 9pt;
    color: #0f172a;
  }}

  /* Callout Boxes */
  .callout {{
    padding: 6px 10px;
    border-radius: 5px;
    margin: 6px 0;
    font-size: 8pt;
    border-left: 3px solid;
  }}

  .callout-info {{
    background: #eff6ff;
    border-color: #3b82f6;
    color: #1e40af;
  }}

  .callout-warning {{
    background: #fffbeb;
    border-color: #f59e0b;
    color: #92400e;
  }}

  .callout-success {{
    background: #f0fdf4;
    border-color: #10b981;
    color: #065f46;
  }}

  /* Tables */
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 6px 0 8px 0;
    font-size: 8pt;
  }}

  th, td {{
    border: 1px solid #cbd5e1;
    padding: 4px 6px;
    text-align: left;
  }}

  th {{
    background: #f1f5f9;
    color: #0f172a;
    font-weight: 700;
  }}

  tr:nth-child(even) {{
    background: #f8fafc;
  }}

  .two-col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }}

  .badge-tag {{
    display: inline-block;
    padding: 1.5px 6px;
    border-radius: 3px;
    font-size: 7pt;
    font-weight: 700;
    text-transform: uppercase;
  }}
  .badge-green {{ background: #d1fae5; color: #065f46; }}
  .badge-blue {{ background: #dbeafe; color: #1e40af; }}
  .badge-amber {{ background: #fef3c7; color: #92400e; }}

  .image-box {{
    margin: 6px 0;
    text-align: center;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 4px;
    background: #f8fafc;
  }}

  .image-box img {{
    max-width: 100%;
    max-height: 180px;
    border-radius: 4px;
  }}

  .image-caption {{
    font-size: 7pt;
    color: #64748b;
    margin-top: 2px;
    font-style: italic;
  }}
</style>
</head>
<body>

<!-- ======================================================================= -->
<!-- PAGE 1: COVER PAGE                                                      -->
<!-- ======================================================================= -->
<div class="page">
  <div class="cover-container">
    <div class="cover-header" style="text-align: center;">
      <div class="cover-badge">Official Client Onboarding & Operator Manual</div>
      <div class="cover-logo-box">3D</div>
      <div class="cover-title">3D Model Viewer</div>
      <div class="cover-subtitle">Complete Client Walkthrough: Download to Inspection</div>
      <div class="cover-description">
        A step-by-step practical guide written specifically for clients and team members. Explains how to download the executable from Google Drive, launch it on Windows, activate your machine hardware license, and inspect 3D CAD models easily without requiring CAD software.
      </div>
    </div>

    <div>
      <div class="cover-grid">
        <div class="cover-grid-card">
          <span class="badge-tag badge-blue" style="margin-bottom: 4px;">Phase 1</span>
          <strong>Download & Setup</strong>
          <p>Download from Google Drive, unblock Windows SmartScreen, and create a desktop shortcut.</p>
        </div>
        <div class="cover-grid-card">
          <span class="badge-tag badge-amber" style="margin-bottom: 4px;">Phase 2</span>
          <strong>License & Login</strong>
          <p>Generate your hardware parameter request and unlock your workstation with your admin key.</p>
        </div>
        <div class="cover-grid-card">
          <span class="badge-tag badge-green" style="margin-bottom: 4px;">Phase 3</span>
          <strong>3D CAD Inspection</strong>
          <p>Drag & drop models, orbit, zoom, use X-Ray mode, and export web-ready GLB files.</p>
        </div>
      </div>
    </div>

    <div class="cover-bottom-bar">
      <div>
        <span>Document ID</span>
        <strong>DOC-3DMV-CLIENT-08P</strong>
      </div>
      <div>
        <span>Application Version</span>
        <strong>Release 1.0.0 (Windows x64)</strong>
      </div>
      <div>
        <span>Deployment Target</span>
        <strong>Portable Single-File (.exe)</strong>
      </div>
      <div>
        <span>Publication Date</span>
        <strong>November 2026</strong>
      </div>
    </div>
  </div>
</div>

<!-- ======================================================================= -->
<!-- PAGE 2: INTRODUCTION, SUPPORTED FORMATS & SYSTEM SPECS                 -->
<!-- ======================================================================= -->
<div class="page">
  <div>
    <div class="page-header">
      <span>3D Model Viewer &bull; Client Guide</span>
      <span>Section 1 & 2 &bull; Overview & Formats</span>
    </div>

    <h1 class="section-title">1. Introduction & Supported Formats</h1>
    <p>
      The <strong>3D Model Viewer</strong> is an enterprise-grade, lightweight desktop application engineered to open, convert, and inspect industrial 3D Computer-Aided Design (CAD) models without requiring commercial CAD licenses (such as SolidWorks, CATIA, or Siemens NX). It runs as a self-contained executable on Microsoft Windows.
    </p>

    <h2 class="sub-title">1.1 Supported 3D CAD File Formats</h2>
    <p>The application natively parses and converts 12 industry-standard 3D formats:</p>

    <table>
      <thead>
        <tr>
          <th>Format</th>
          <th>Full Name & Standard</th>
          <th>Typical Source & Application</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><code>.step</code>, <code>.stp</code></td>
          <td>Standard for Product Model Data (ISO 10303)</td>
          <td>Universal solid CAD exchange (SolidWorks, Inventor, Fusion 360, Creo).</td>
        </tr>
        <tr>
          <td><code>.stl</code></td>
          <td>Stereolithography / Standard Triangle Mesh</td>
          <td>3D printing slicers, scan models, rapid prototyping geometry.</td>
        </tr>
        <tr>
          <td><code>.sldprt</code></td>
          <td>SolidWorks Part Document</td>
          <td>Direct mechanical engineering parts modeled in Dassault SolidWorks.</td>
        </tr>
        <tr>
          <td><code>.igs</code>, <code>.iges</code></td>
          <td>Initial Graphics Exchange Specification</td>
          <td>Surfaces, wireframes, and automotive/aerospace body tooling.</td>
        </tr>
        <tr>
          <td><code>.dxf</code></td>
          <td>AutoCAD Drawing Exchange Format</td>
          <td>2D/3D architectural elevations, CNC cutting profiles, mechanical drafts.</td>
        </tr>
        <tr>
          <td><code>.obj</code></td>
          <td>Wavefront 3D Object Format</td>
          <td>Polygonal 3D meshes with vertex normals and surface mapping.</td>
        </tr>
        <tr>
          <td><code>.3mf</code></td>
          <td>3D Manufacturing Format</td>
          <td>Modern additive manufacturing format containing full color/materials.</td>
        </tr>
        <tr>
          <td><code>.ply</code></td>
          <td>Polygon File Format (Stanford Triangle)</td>
          <td>3D optical scan clouds, photogrammetry models, LIDAR data.</td>
        </tr>
        <tr>
          <td><code>.fbx</code>, <code>.dae</code></td>
          <td>Autodesk Filmbox & COLLADA Exchange</td>
          <td>Animation, visual rendering, architectural walkthroughs, and games.</td>
        </tr>
        <tr>
          <td><code>.wrl</code></td>
          <td>Virtual Reality Modeling Language (VRML)</td>
          <td>Legacy 3D web geometry and scientific visualization data.</td>
        </tr>
      </tbody>
    </table>

    <h1 class="section-title" style="margin-top: 10px;">2. System & Hardware Requirements</h1>
    <p>The viewer is optimized to run smoothly on standard office and engineering laptops:</p>

    <table>
      <thead>
        <tr>
          <th>Requirement</th>
          <th>Minimum Specification</th>
          <th>Recommended Production Setup</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Operating System</strong></td>
          <td>Windows 10 (64-Bit), Build 1909 or higher</td>
          <td>Windows 11 (64-Bit) or Windows 10 Pro (64-Bit)</td>
        </tr>
        <tr>
          <td><strong>Processor (CPU)</strong></td>
          <td>Dual-Core Intel Core i3 / AMD Ryzen 3 (2.0 GHz)</td>
          <td>Quad-Core+ Intel Core i5/i7/i9 or AMD Ryzen 5/7/9</td>
        </tr>
        <tr>
          <td><strong>Memory (RAM)</strong></td>
          <td>4 GB RAM</td>
          <td>8 GB to 16 GB RAM (for large STEP assemblies &gt;50MB)</td>
        </tr>
        <tr>
          <td><strong>Graphics (GPU)</strong></td>
          <td>Intel UHD 620 with WebGL 2.0 / OpenGL 3.3</td>
          <td>Dedicated NVIDIA GeForce / AMD Radeon GPU (2GB+ VRAM)</td>
        </tr>
        <tr>
          <td><strong>Storage Space</strong></td>
          <td>500 MB free space</td>
          <td>1 GB+ SSD storage for fast conversion cache</td>
        </tr>
        <tr>
          <td><strong>Dependencies</strong></td>
          <td><strong>None.</strong> 100% self-contained.</td>
          <td>No Python, Node.js, or FreeCAD installation needed.</td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="page-footer">
    <span>3D Model Viewer &bull; Client Onboarding Guide</span>
    <span>Page 2 of 8</span>
  </div>
</div>

<!-- ======================================================================= -->
<!-- PAGE 3: GOOGLE DRIVE DOWNLOAD & SETUP                                  -->
<!-- ======================================================================= -->
<div class="page">
  <div>
    <div class="page-header">
      <span>3D Model Viewer &bull; Client Guide</span>
      <span>Section 3 &bull; Download & Setup</span>
    </div>

    <h1 class="section-title">3. Downloading from Google Drive & Setup</h1>
    <p>
      Your software provider has shared a Google Drive link containing the <strong>3D Model Viewer</strong>. Follow these simple steps to download and set up the application:
    </p>

    <div class="step-box">
      <div class="step-pill">Step 1</div>
      <div class="step-body">
        <h3>Open the Google Drive Link</h3>
        <p>Open the provided Google Drive link in your web browser (Chrome, Edge, Firefox, or Brave).</p>
      </div>
    </div>

    <div class="step-box">
      <div class="step-pill">Step 2</div>
      <div class="step-body">
        <h3>Select the Application File</h3>
        <p>Locate the portable single-file executable:</p>
        <p style="margin: 2px 0;"><strong><code>3D Model Viewer 1.0.0.exe</code></strong> <span class="badge-tag badge-green">Recommended Portable (~228 MB)</span></p>
        <p style="font-size: 7.5pt; color: #64748b; margin: 0;"><em>(If an installer is preferred, select <code>3D Model Viewer Setup 1.0.0.exe</code> (~236 MB).)</em></p>
      </div>
    </div>

    <div class="step-box">
      <div class="step-pill">Step 3</div>
      <div class="step-body">
        <h3>Download the File (Handling the Virus Scan Warning)</h3>
        <p>Right-click the file and click <strong>Download</strong>. Google Drive will display a prompt:</p>
        <div class="callout callout-info" style="margin: 2px 0;">
          <em>"Google Drive can't scan this file for viruses. 3D Model Viewer 1.0.0.exe is too large (228 MB) for Google to scan. Only download this file if you trust the sender."</em>
        </div>
        <p style="margin-top: 2px;">Click the blue button labeled <strong>"Download anyway"</strong>. Allow the download to complete in your <code>Downloads</code> folder.</p>
      </div>
    </div>

    <div class="step-box">
      <div class="step-pill">Step 4</div>
      <div class="step-body">
        <h3>Move to a Permanent Folder & Create a Desktop Shortcut</h3>
        <ol style="margin-bottom: 0;">
          <li>Move <code>3D Model Viewer 1.0.0.exe</code> from <code>Downloads</code> to <code>C:\3D Model Viewer</code> or your <code>Desktop</code>.</li>
          <li>Right-click the file &rarr; select <strong>Send to</strong> &rarr; click <strong>Desktop (create shortcut)</strong>.</li>
        </ol>
      </div>
    </div>

    <div class="step-box">
      <div class="step-pill">Step 5</div>
      <div class="step-body">
        <h3>Handling Microsoft Defender SmartScreen on First Launch</h3>
        <p>When launching for the first time, Windows Defender may show a blue alert window:</p>
        <div class="callout callout-warning" style="margin: 2px 0;">
          <em>"Windows protected your PC — Microsoft Defender SmartScreen prevented an unrecognized app from starting."</em>
        </div>
        <p style="margin: 3px 0 0 0;"><strong>Approval steps:</strong></p>
        <ol style="margin-bottom: 0;">
          <li>Click the underlined text: <strong>"More info"</strong>.</li>
          <li>Click the button: <strong>"Run anyway"</strong> in the bottom-right corner.</li>
        </ol>
        <p style="font-size: 7.5pt; color: #64748b; margin-top: 2px;"><em>Windows will remember your approval. You will never be asked again.</em></p>
      </div>
    </div>

    <div class="callout callout-success" style="margin-top: 6px;">
      <strong>Zero Extra Files Needed:</strong> The single <code>.exe</code> file contains all CAD kernels, graphic engines, and DLLs internally. No folders or runtime scripts need to be installed.
    </div>
  </div>

  <div class="page-footer">
    <span>3D Model Viewer &bull; Client Onboarding Guide</span>
    <span>Page 3 of 8</span>
  </div>
</div>

<!-- ======================================================================= -->
<!-- PAGE 4: LICENSE LOGIN & MACHINE AUTHENTICATION                         -->
<!-- ======================================================================= -->
<div class="page">
  <div>
    <div class="page-header">
      <span>3D Model Viewer &bull; Client Guide</span>
      <span>Section 4 &bull; Machine Licensing & Login</span>
    </div>

    <h1 class="section-title">4. Machine License Setup & Login</h1>
    <p>
      The 3D Model Viewer uses secure, hardware-bound machine authentication. You do not need a username or password. Access is granted through a cryptographic license key generated specifically for your workstation.
    </p>

    <div class="callout callout-info">
      <strong>Important Notice:</strong> License keys are issued strictly by your <strong>Software Administrator</strong>. The client app extracts your hardware parameters so the Administrator can generate your key.
    </div>

    <h2 class="sub-title">4.1 Step-by-Step Activation Workflow</h2>

    <div class="step-box">
      <div class="step-pill">Step 1</div>
      <div class="step-body">
        <h3>Launch the Application</h3>
        <p>Double-click your desktop shortcut. The splash screen will state <em>"Checking machine license authentication..."</em> for 1 second, then open the License Gate.</p>
      </div>
    </div>

    <div class="step-box">
      <div class="step-pill">Step 2</div>
      <div class="step-body">
        <h3>Download Hardware Machine Request File</h3>
        <p>Inside the License modal, click the blue button: <strong>"Download Machine Request (.txt)"</strong>. The software automatically generates a file containing your hardware fingerprint:</p>
        <pre>==========================================
      HARDWARE MACHINE REQUEST GENERATED   
==========================================
MAC Address:         BCDAA3887C47
System UUID:         33444335-3732-3934-4D30-303937324435
Motherboard Serial:  PLFDL048JIA2L4
BIOS Serial:         5CD32749M0
Disk Serials:        ACE4_2E00_354B_B501_2EE4_AC00_0000_0001.
SHA-256 Fingerprint: 413897F413AF25B3BBC69143B705D2DB19A2649DF25201A6C5FDB5A52B63AC93
------------------------------------------</pre>
      </div>
    </div>

    <div class="step-box">
      <div class="step-pill">Step 3</div>
      <div class="step-body">
        <h3>Send File to Administrator</h3>
        <p>Open your <code>Downloads</code> folder, locate <code>machine_request_&lt;YourMAC&gt;.txt</code>, and email it to your Software Administrator.</p>
      </div>
    </div>

    <div class="step-box">
      <div class="step-pill">Step 4</div>
      <div class="step-body">
        <h3>Enter and Activate Your Key</h3>
        <p>Your Administrator will provide your signed license key (as text or a <code>.lic</code> file):</p>
        <ol style="margin-bottom: 0;">
          <li>Return to the 3D Model Viewer window. The <strong>License Key</strong> input box is clean and empty.</li>
          <li>Paste the key string into the box, or click <strong>"Upload License File"</strong> to select the <code>.lic</code> file.</li>
          <li>Click the green button: <strong>"Activate License"</strong>.</li>
        </ol>
      </div>
    </div>

    <div class="step-box">
      <div class="step-pill">Step 5</div>
      <div class="step-body">
        <h3>Workstation Unlocked</h3>
        <p>A green banner confirms: <em>"License activated! 3D Model Viewer is now unlocked."</em> The header bar updates to show <code>[✔ License Active (365d)]</code> and the main 3D workspace opens.</p>
      </div>
    </div>
  </div>

  <div class="page-footer">
    <span>3D Model Viewer &bull; Client Onboarding Guide</span>
    <span>Page 4 of 8</span>
  </div>
</div>

<!-- ======================================================================= -->
<!-- PAGE 5: USER INTERFACE TOUR & FILE IMPORT                              -->
<!-- ======================================================================= -->
<div class="page">
  <div>
    <div class="page-header">
      <span>3D Model Viewer &bull; Client Guide</span>
      <span>Section 5 &bull; UI Tour & File Import</span>
    </div>

    <h1 class="section-title">5. User Interface & Importing 3D Models</h1>
    <p>
      The 3D Model Viewer interface features a dark slate header bar, an expansive 3D canvas stage, an interactive navigation cube, and an ergonomic right-hand inspection sidebar.
    </p>

    <div class="image-box">
      <img src="data:image/jpeg;base64,{b64_viewer}" alt="3D Model Viewer Main Interface" />
      <div class="image-caption">Figure 5.1: Main 3D Viewport with Navigation Cube (top-right) and Control Sidebar (right).</div>
    </div>

    <h2 class="sub-title">5.1 Step-by-Step 3D File Import</h2>

    <div class="step-box">
      <div class="step-pill">1</div>
      <div class="step-body">
        <h3>Open File Selection Dialog</h3>
        <p>Drag and drop any 3D file into the central dashed box, or click the green button labeled <strong>"Select 3D Files"</strong>.</p>
      </div>
    </div>

    <div class="step-box">
      <div class="step-pill">2</div>
      <div class="step-body">
        <h3>Select Your CAD File</h3>
        <p>Choose your file (e.g. <code>.step</code>, <code>.stl</code>, <code>.sldprt</code>, <code>.dxf</code>, <code>.obj</code>). You can select multiple files at once for batch conversion.</p>
      </div>
    </div>

    <div class="step-box">
      <div class="step-pill">3</div>
      <div class="step-body">
        <h3>Click "Convert & View Models"</h3>
        <p>Review the queued file name, format badge, and size. Click the green button: <strong>"Convert & View Models"</strong>. A progress bar will track conversion, and the 3D model will appear centered in the viewport!</p>
      </div>
    </div>

    <div class="callout callout-info">
      <strong>Fast Local Processing:</strong> All conversion operations execute 100% locally on your computer. Your proprietary CAD files are never transmitted to the internet or cloud.
    </div>
  </div>

  <div class="page-footer">
    <span>3D Model Viewer &bull; Client Onboarding Guide</span>
    <span>Page 5 of 8</span>
  </div>
</div>

<!-- ======================================================================= -->
<!-- PAGE 6: 3D NAVIGATION & VIEWPORT CONTROLS                              -->
<!-- ======================================================================= -->
<div class="page">
  <div>
    <div class="page-header">
      <span>3D Model Viewer &bull; Client Guide</span>
      <span>Section 6 &bull; 3D Navigation & Controls</span>
    </div>

    <h1 class="section-title">6. 3D Model Navigation & Controls</h1>
    <p>
      Inspect your 3D parts with high-precision orbit, pan, and zoom controls:
    </p>

    <table>
      <thead>
        <tr>
          <th>Goal / Action</th>
          <th>Mouse Input</th>
          <th>Result in Viewport</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Orbit / Rotate</strong></td>
          <td><strong>Left-Click + Hold + Drag</strong></td>
          <td>Rotates model smoothly in 360° virtual space around its center.</td>
        </tr>
        <tr>
          <td><strong>Pan / Translate</strong></td>
          <td><strong>Right-Click + Drag</strong> (or <strong>Shift + Left-Click</strong>)</td>
          <td>Slides the camera laterally up, down, left, or right.</td>
        </tr>
        <tr>
          <td><strong>Zoom In / Out</strong></td>
          <td><strong>Scroll Wheel Up / Down</strong></td>
          <td>Dollies camera closer for fine tolerances or pulls back for full view.</td>
        </tr>
      </tbody>
    </table>

    <h2 class="sub-title">6.1 The Navigation Cube (ViewCube)</h2>
    <p>Located in the upper-right corner of the 3D viewport:</p>
    <ul>
      <li><strong>Click Any Face:</strong> Clicking <strong>FRONT</strong>, <strong>BACK</strong>, <strong>TOP</strong>, <strong>BOTTOM</strong>, <strong>LEFT</strong>, or <strong>RIGHT</strong> snaps the camera to that exact orthogonal elevation.</li>
      <li><strong>Directional Arrows (<code>&uarr;</code>, <code>&darr;</code>, <code>&larr;</code>, <code>&rarr;</code>):</strong> Steps the viewing angle around the model in 90-degree increments.</li>
      <li><strong>Drag the Cube:</strong> Left-click and drag the cube directly to rotate the model synchronously.</li>
    </ul>

    <h2 class="sub-title">6.2 The Home View Button</h2>
    <p>
      Located directly underneath the navigation cube is the <strong><code>🏠 Home</code></strong> button. If you zoom too far, pan off-screen, or lose your orientation, click <strong>Home</strong> to instantly re-center the model in the default <strong>Isometric (Top-Front-Right)</strong> perspective.
    </p>

    <h2 class="sub-title">6.3 Automated Turntable Revolve</h2>
    <p>
      For presentations, design reviews, or hands-free inspection, the application includes an automated revolve engine:
    </p>
    <ul>
      <li><strong>Start Revolve:</strong> In the right sidebar, click the green <strong>"Start Revolve"</strong> button. The model will begin spinning continuously.</li>
      <li><strong>Stop Revolve:</strong> Click the button again (labeled <em>"Stop Revolve"</em>) to pause at any angle.</li>
      <li><strong>Axis Selection:</strong> Choose rotation along the <strong>Y-Axis</strong> (standard turntable spin), <strong>X-Axis</strong> (pitch), or <strong>Z-Axis</strong> (roll).</li>
      <li><strong>Speed Slider:</strong> Adjust the spin velocity from slow inspection to continuous demonstration.</li>
    </ul>
  </div>

  <div class="page-footer">
    <span>3D Model Viewer &bull; Client Onboarding Guide</span>
    <span>Page 6 of 8</span>
  </div>
</div>

<!-- ======================================================================= -->
<!-- PAGE 7: VISUAL STYLES, LIGHTING & EXPORT                               -->
<!-- ======================================================================= -->
<div class="page">
  <div>
    <div class="page-header">
      <span>3D Model Viewer &bull; Client Guide</span>
      <span>Section 7 &bull; Visual Styles & Export</span>
    </div>

    <h1 class="section-title">7. Visual Inspection Styles & Export</h1>
    <p>
      Switch between 9 specialized display modes using the <strong>Display Mode</strong> dropdown in the right sidebar:
    </p>

    <table>
      <thead>
        <tr>
          <th>Display Mode</th>
          <th>Visual Appearance</th>
          <th>Best Inspection Use Case</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>1. Shaded</strong></td>
          <td>Photorealistic solid surface with smooth reflections.</td>
          <td>General design review, aesthetics, customer presentation.</td>
        </tr>
        <tr>
          <td><strong>2. Shaded with Hidden Edges</strong></td>
          <td>Solid surfaces with translucent internal outlines.</td>
          <td>Inspecting internal ribs, wall thickness, and hidden features.</td>
        </tr>
        <tr>
          <td><strong>3. Shaded with Visible Edges Only</strong></td>
          <td>Solid model with crisp dark contour outlines.</td>
          <td>CAD blueprint look, part separation, and edge verification.</td>
        </tr>
        <tr>
          <td><strong>4. Wireframe</strong></td>
          <td>Transparent polygon cage showing vertices and edges.</td>
          <td>Mesh quality analysis, triangle density, vertex inspection.</td>
        </tr>
        <tr>
          <td><strong>5. X-Ray (Translucent Glass)</strong></td>
          <td>Cyan transparent glass allowing light through outer skin.</td>
          <td><strong>Best Feature:</strong> Reveals internal holes, bores, and hollow cavities!</td>
        </tr>
        <tr>
          <td><strong>6. Sketchy</strong></td>
          <td>Warm hand-drawn pencil/parchment styling.</td>
          <td>Non-photorealistic styling, proposal draft presentations.</td>
        </tr>
        <tr>
          <td><strong>7. Conceptual</strong></td>
          <td>High-contrast faceted technical shading.</td>
          <td>Tooling reviews, facet analysis, and geometric evaluation.</td>
        </tr>
      </tbody>
    </table>

    <h2 class="sub-title">7.1 Studio Lighting & Drop Shadows</h2>
    <ul>
      <li><strong>6 Curated Lighting Presets:</strong> Choose between <strong>Studio</strong> (neutral daylight), <strong>Warm</strong> (gold/bronze), <strong>Cool</strong> (machined steel), <strong>Sunset</strong>, <strong>Ocean</strong>, or <strong>Vibrant</strong>.</li>
      <li><strong>Drop Shadows:</strong> Toggle the <strong>Shadows</strong> switch to cast soft realistic contact shadows on a virtual ground plane.</li>
      <li><strong>Surface Tuning:</strong> Adjust <strong>Roughness</strong> (matte to mirror) and <strong>Metalness</strong> sliders.</li>
    </ul>

    <h2 class="sub-title">7.2 Downloading the Converted File (GLB Export)</h2>
    <p>
      Click the green button: <strong>"Download GLB"</strong> in the sidebar. An optimized, lightweight 3D binary file (<code>.glb</code>) is saved to your computer, compatible with Windows 3D Viewer, mobile apps, and 3D websites.
    </p>

    <h2 class="sub-title">7.3 Converting Your Next Model</h2>
    <p>
      Click the bottom button in the sidebar: <strong>"Convert Another"</strong>. The viewport clears cleanly and returns you to the file upload screen.
    </p>
  </div>

  <div class="page-footer">
    <span>3D Model Viewer &bull; Client Onboarding Guide</span>
    <span>Page 7 of 8</span>
  </div>
</div>

<!-- ======================================================================= -->
<!-- PAGE 8: TROUBLESHOOTING, FAQ & SUPPORT                                 -->
<!-- ======================================================================= -->
<div class="page">
  <div>
    <div class="page-header">
      <span>3D Model Viewer &bull; Client Guide</span>
      <span>Section 8 &bull; Troubleshooting & Support</span>
    </div>

    <h1 class="section-title">8. Troubleshooting, FAQ & Support</h1>

    <table>
      <thead>
        <tr>
          <th style="width: 32%;">Common Question / Issue</th>
          <th style="width: 68%;">Simple Verified Solution</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Windows Defender SmartScreen Alert</strong></td>
          <td>Click <strong>"More info"</strong> &rarr; click <strong>"Run anyway"</strong>. Normal for proprietary business tools.</td>
        </tr>
        <tr>
          <td><strong>Canvas opens empty or gray</strong></td>
          <td>Click <strong>"Convert Another"</strong> in the sidebar. This resets the viewer cache and opens the upload screen.</td>
        </tr>
        <tr>
          <td><strong>Where do I get my license key?</strong></td>
          <td>Click <strong>"Download Machine Request (.txt)"</strong> in the license window and email that file to your Administrator.</td>
        </tr>
        <tr>
          <td><strong>How do I inspect hollow channels?</strong></td>
          <td>Change Display Mode to <strong>X-Ray</strong> in the sidebar. Outer surfaces become translucent cyan glass.</td>
        </tr>
        <tr>
          <td><strong>Zooming stops responding</strong></td>
          <td>Camera reached the safety distance threshold. Click <code>Reset View</code> or <code>🏠 Home</code> to re-center.</td>
        </tr>
        <tr>
          <td><strong>Can I convert multiple files at once?</strong></td>
          <td>Yes! Drag and drop multiple files into the upload zone to queue and convert them in batch.</td>
        </tr>
      </tbody>
    </table>

    <h2 class="sub-title">8.1 Keyboard & Mouse Shortcuts Reference</h2>
    <table>
      <thead>
        <tr>
          <th>Input</th>
          <th>Action</th>
          <th>Function</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Left Mouse Drag</strong></td>
          <td>Orbit / Tumble</td>
          <td>Rotates the 3D scene around model center.</td>
        </tr>
        <tr>
          <td><strong>Right Mouse Drag</strong></td>
          <td>Pan / Translate</td>
          <td>Slides camera up, down, left, or right.</td>
        </tr>
        <tr>
          <td><strong>Mouse Scroll Wheel</strong></td>
          <td>Dolly Zoom</td>
          <td>Zooms camera toward or away from cursor focus.</td>
        </tr>
        <tr>
          <td><strong>Click ViewCube Face</strong></td>
          <td>Orthographic Snap</td>
          <td>Snaps view to FRONT, BACK, TOP, BOTTOM, LEFT, RIGHT.</td>
        </tr>
        <tr>
          <td><strong>W, A, S, D / Q, E</strong></td>
          <td>Fly Mode Navigation</td>
          <td>Walk forward, back, left, right, up, down in First-Person Fly Mode.</td>
        </tr>
      </tbody>
    </table>

    <h2 class="sub-title">8.2 Help Desk & Technical Support</h2>
    <div class="callout callout-info" style="margin-bottom: 0;">
      <p style="margin-bottom: 3px;"><strong>Technical Support Desk:</strong> 3D Model Viewer Engineering Team</p>
      <p style="margin-bottom: 3px;"><strong>Administrator Email:</strong> <code>admin@modelviewer.internal</code> &bull; <code>support@modelviewer.internal</code></p>
      <p style="margin-bottom: 3px;"><strong>Executable:</strong> <code>3D Model Viewer 1.0.0.exe</code> (Portable Edition)</p>
      <p style="margin-bottom: 0;"><strong>System Compatibility:</strong> Windows 10 &bull; Windows 11 (64-Bit)</p>
    </div>
  </div>

  <div class="page-footer">
    <span>3D Model Viewer &bull; Client Onboarding Guide</span>
    <span>Page 8 of 8</span>
  </div>
</div>

</body>
</html>
"""

output_html = os.path.join(workspace_root, "3D_Model_Viewer_Client_Onboarding_Guide.html")
output_pdf = os.path.join(workspace_root, "3D_Model_Viewer_Client_Onboarding_Guide.pdf")

with open(output_html, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"HTML client guide written to: {output_html}")

edge_paths = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe"
]

browser_exe = None
for p in edge_paths:
    if os.path.exists(p):
        browser_exe = p
        break

if not browser_exe:
    print("ERROR: No compatible headless browser found.")
    sys.exit(1)

cmd = [
    browser_exe,
    "--headless",
    "--disable-gpu",
    "--no-pdf-header-footer",
    f"--print-to-pdf={output_pdf}",
    output_html
]

ret = subprocess.run(cmd, capture_output=True, text=True)
if os.path.exists(output_pdf) and os.path.getsize(output_pdf) > 0:
    print(f"SUCCESS: Client Onboarding PDF generated at {output_pdf} (Size: {os.path.getsize(output_pdf)} bytes)")
else:
    print(f"ERROR: {ret.stderr}")
    sys.exit(1)

