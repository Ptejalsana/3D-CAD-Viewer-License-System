import os
import sys
import base64
import subprocess

def get_base64_image(file_path):
    if os.path.exists(file_path):
        with open(file_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    return ""

workspace_root = os.path.abspath(os.path.dirname(__file__))
p_viewer_img = r"C:\Users\tejal\.gemini\antigravity\brain\71f7009e-dc11-47b3-a950-6f6717b8e17d\.user_uploaded\media_1793681517752_853c59b8.jpg"
p_error_img = r"C:\Users\tejal\.gemini\antigravity\brain\71f7009e-dc11-47b3-a950-6f6717b8e17d\.user_uploaded\media_1793677580651_a42e5954.jpg"

b64_viewer = get_base64_image(p_viewer_img)
b64_error = get_base64_image(p_error_img)

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>3D Model Viewer - Client Onboarding & Quick-Start Guide</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 16mm 16mm 16mm 16mm;
    @bottom-right {{
      content: "Page " counter(page);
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
    line-height: 1.55;
    font-size: 9.5pt;
    margin: 0;
    padding: 0;
  }}

  .page-break {{
    page-break-before: always;
  }}

  .avoid-break {{
    page-break-inside: avoid;
  }}

  h1, h2, h3, h4 {{
    color: #0f172a;
    font-weight: 700;
    margin-top: 0;
  }}

  h1 {{
    font-size: 20pt;
    border-bottom: 2px solid #059669;
    padding-bottom: 6px;
    margin-bottom: 14px;
    margin-top: 10px;
    color: #065f46;
  }}

  h2 {{
    font-size: 13pt;
    color: #065f46;
    border-left: 4px solid #10b981;
    padding-left: 10px;
    margin-top: 16px;
    margin-bottom: 8px;
  }}

  h3 {{
    font-size: 11pt;
    color: #1e293b;
    margin-top: 12px;
    margin-bottom: 6px;
  }}

  p {{
    margin-top: 0;
    margin-bottom: 8px;
    text-align: justify;
  }}

  ul, ol {{
    margin-top: 0;
    margin-bottom: 10px;
    padding-left: 20px;
  }}

  li {{
    margin-bottom: 4px;
  }}

  code {{
    background: #f1f5f9;
    color: #0f766e;
    padding: 2px 5px;
    border-radius: 4px;
    font-size: 8.5pt;
    font-family: Consolas, "Courier New", monospace;
  }}

  pre {{
    background: #0f172a;
    color: #e2e8f0;
    padding: 10px 14px;
    border-radius: 6px;
    font-size: 8pt;
    font-family: Consolas, monospace;
    overflow-x: auto;
    margin: 8px 0;
  }}

  /* Cover Page */
  .cover-page {{
    height: 100vh;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 35px 25px 25px 25px;
    border: 3px solid #059669;
    border-radius: 12px;
    background: linear-gradient(180deg, #ffffff 0%, #f0fdf4 100%);
  }}

  .cover-header {{
    text-align: center;
  }}

  .cover-badge {{
    display: inline-block;
    background: #059669;
    color: #ffffff;
    font-size: 8.5pt;
    font-weight: 700;
    padding: 6px 16px;
    border-radius: 20px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-bottom: 20px;
  }}

  .cover-logo-box {{
    margin: 0 auto 16px auto;
    width: 85px;
    height: 85px;
    background: linear-gradient(135deg, #0284c7 0%, #059669 100%);
    border-radius: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #ffffff;
    font-size: 34pt;
    font-weight: 800;
    box-shadow: 0 10px 25px rgba(5, 150, 105, 0.25);
  }}

  .cover-title {{
    font-size: 28pt;
    color: #0f172a;
    margin-bottom: 8px;
    letter-spacing: -0.5px;
    font-weight: 800;
  }}

  .cover-subtitle {{
    font-size: 13.5pt;
    color: #059669;
    font-weight: 600;
    margin-bottom: 12px;
  }}

  .cover-description {{
    font-size: 10pt;
    color: #475569;
    max-width: 520px;
    margin: 0 auto;
    line-height: 1.6;
  }}

  .workflow-cards-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 10px;
    margin: 25px 0;
  }}

  .workflow-card {{
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-top: 4px solid #059669;
    padding: 12px 10px;
    border-radius: 8px;
    text-align: center;
  }}

  .workflow-card .step-tag {{
    display: inline-block;
    background: #e6f4ea;
    color: #059669;
    font-size: 7.5pt;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 10px;
    margin-bottom: 6px;
    text-transform: uppercase;
  }}

  .workflow-card strong {{
    display: block;
    font-size: 9.5pt;
    color: #0f172a;
    margin-bottom: 4px;
  }}

  .workflow-card p {{
    font-size: 8pt;
    color: #64748b;
    margin: 0;
    text-align: center;
  }}

  .cover-footer {{
    background: #0f172a;
    color: #f8fafc;
    padding: 14px 18px;
    border-radius: 8px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 8.5pt;
  }}

  .cover-footer div span {{
    color: #94a3b8;
    display: block;
    font-size: 7.5pt;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }}

  /* Step Cards */
  .step-box {{
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 12px 14px;
    margin-bottom: 10px;
    display: flex;
    gap: 12px;
    align-items: flex-start;
  }}

  .step-pill {{
    background: #10b981;
    color: #ffffff;
    font-weight: 700;
    font-size: 9.5pt;
    padding: 3px 10px;
    border-radius: 6px;
    flex-shrink: 0;
    margin-top: 2px;
  }}

  .step-body {{
    flex: 1;
  }}

  .step-body h3 {{
    margin: 0 0 4px 0;
    font-size: 10.5pt;
    color: #0f172a;
  }}

  /* Callout Boxes */
  .callout {{
    padding: 10px 14px;
    border-radius: 6px;
    margin: 10px 0;
    font-size: 8.5pt;
    border-left: 4px solid;
  }}

  .callout-info {{
    background: #eff6ff;
    border-color: #3b82f6;
    color: #1e40af;
  }}

  .callout-success {{
    background: #f0fdf4;
    border-color: #10b981;
    color: #065f46;
  }}

  .callout-warning {{
    background: #fffbeb;
    border-color: #f59e0b;
    color: #92400e;
  }}

  .callout-danger {{
    background: #fef2f2;
    border-color: #ef4444;
    color: #991b1b;
  }}

  /* Tables */
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0 14px 0;
    font-size: 8.5pt;
  }}

  th, td {{
    border: 1px solid #cbd5e1;
    padding: 6px 9px;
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
    gap: 10px;
  }}

  .badge-tag {{
    display: inline-block;
    padding: 2px 7px;
    border-radius: 4px;
    font-size: 7.5pt;
    font-weight: 700;
    text-transform: uppercase;
  }}
  .badge-green {{ background: #d1fae5; color: #065f46; }}
  .badge-blue {{ background: #dbeafe; color: #1e40af; }}
  .badge-amber {{ background: #fef3c7; color: #92400e; }}

  .image-box {{
    margin: 10px 0;
    text-align: center;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 6px;
    background: #f8fafc;
  }}

  .image-box img {{
    max-width: 100%;
    max-height: 220px;
    border-radius: 4px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.08);
  }}

  .image-caption {{
    font-size: 7.5pt;
    color: #64748b;
    margin-top: 4px;
    font-style: italic;
  }}
</style>
</head>
<body>

<!-- COVER PAGE -->
<div class="cover-page">
  <div class="cover-header">
    <div class="cover-badge">Client Onboarding & User Manual</div>
    <div class="cover-logo-box">3D</div>
    <div class="cover-title">3D Model Viewer</div>
    <div class="cover-subtitle">Complete Client Walkthrough: From Google Drive Download to Inspection</div>
    <div class="cover-description">
      A simple, step-by-step pictorial guide written for clients and team members. Explains how to download the executable from the cloud drive, set it up on Windows, obtain and activate your machine license, and inspect 3D CAD models easily.
    </div>
  </div>

  <div>
    <div class="workflow-cards-grid">
      <div class="workflow-card">
        <span class="step-tag">Part 1</span>
        <strong>Download & Setup</strong>
        <p>Save from Google Drive, unblock Windows SmartScreen, and create your desktop shortcut.</p>
      </div>
      <div class="workflow-card">
        <span class="step-tag">Part 2</span>
        <strong>License Login</strong>
        <p>Generate your hardware parameter request and unlock your machine with your admin key.</p>
      </div>
      <div class="workflow-card">
        <span class="step-tag">Part 3</span>
        <strong>3D Model Inspection</strong>
        <p>Drag-and-drop CAD files, orbit, zoom, use X-Ray mode, and export web-ready GLB files.</p>
      </div>
    </div>
  </div>

  <div class="cover-footer">
    <div>
      <span>Document Identifier</span>
      <strong>DOC-3DMV-CLIENT-2026</strong>
    </div>
    <div>
      <span>Executable Target</span>
      <strong>3D Model Viewer 1.0.0.exe (Portable)</strong>
    </div>
    <div>
      <span>Operating System</span>
      <strong>Microsoft Windows 10 / 11 (64-Bit)</strong>
    </div>
    <div>
      <span>Target Audience</span>
      <strong>Client End-Users (No CAD/Coding Skills Needed)</strong>
    </div>
  </div>
</div>

<div class="page-break"></div>

<!-- SECTION 1: DOWNLOADING FROM DRIVE -->
<h1>Part 1: Downloading the App from Google Drive</h1>

<p>
Your software administrator or service provider has shared a Google Drive download link containing the <strong>3D Model Viewer</strong>. Follow these instructions to download the program safely to your computer:
</p>

<div class="step-box avoid-break">
  <div class="step-pill">Step 1.1</div>
  <div class="step-body">
    <h3>Open the Google Drive Link</h3>
    <p>Click on the Google Drive link provided in your email or project chat using any web browser (Google Chrome, Microsoft Edge, Mozilla Firefox, or Brave).</p>
  </div>
</div>

<div class="step-box avoid-break">
  <div class="step-pill">Step 1.2</div>
  <div class="step-body">
    <h3>Identify the File to Download</h3>
    <p>Inside the Google Drive folder, look for the following file:</p>
    <ul>
      <li><strong><code>3D Model Viewer 1.0.0.exe</code></strong> <span class="badge-tag badge-green">Recommended — Portable Edition</span> (~228 MB)</li>
    </ul>
    <p style="font-size: 8pt; color: #475569;">
      <em>Note: If your provider shared an installer edition instead, it will be named <code>3D Model Viewer Setup 1.0.0.exe</code> (~236 MB). Both options work identically, but the Portable edition requires zero installation.</em>
    </p>
  </div>
</div>

<div class="step-box avoid-break">
  <div class="step-pill">Step 1.3</div>
  <div class="step-body">
    <h3>Click the Download Button</h3>
    <p>Right-click the file and click <strong>Download</strong>, or double-click it and click the <strong>Download</strong> button in the top-right corner of the Google Drive preview screen.</p>
  </div>
</div>

<div class="step-box avoid-break">
  <div class="step-pill">Step 1.4</div>
  <div class="step-body">
    <h3>Handling the "File is too large to scan for viruses" Notice</h3>
    <p>Because the executable contains a complete CAD conversion suite and WebGL rendering engine, the file size is approximately 228 MB. Google Drive displays a standard informational prompt:</p>
    <div class="callout callout-info" style="margin: 6px 0;">
      <em>"Google Drive can't scan this file for viruses. 3D Model Viewer 1.0.0.exe is too large (228 MB) for Google to scan. Only download this file if you trust the sender."</em>
    </div>
    <p>Click the blue button labeled <strong>"Download anyway"</strong>.</p>
  </div>
</div>

<div class="step-box avoid-break">
  <div class="step-pill">Step 1.5</div>
  <div class="step-body">
    <h3>Wait for the Download to Complete</h3>
    <p>Look at your browser's download bar. Allow the download to finish completely. The file will be saved in your default <strong>Downloads</strong> folder (<code>C:/Users/&lt;YourName&gt;/Downloads</code>).</p>
  </div>
</div>

<!-- SECTION 2: SETUP AND SHORTCUT -->
<h1>Part 2: Initial Setup & Creating a Desktop Shortcut</h1>

<p>
The Portable Edition is 100% self-contained. You do not need to install Python, Node.js, FreeCAD, or any extra DLL libraries.
</p>

<div class="step-box avoid-break">
  <div class="step-pill">Step 2.1</div>
  <div class="step-body">
    <h3>Move the File to a Permanent Folder</h3>
    <p>To avoid accidentally deleting the program when cleaning your Downloads folder:</p>
    <ol>
      <li>Open your <strong>Downloads</strong> folder.</li>
      <li>Copy or cut <code>3D Model Viewer 1.0.0.exe</code>.</li>
      <li>Create a dedicated folder on your computer, such as <code>C:/3D Model Viewer</code> or inside your <code>Documents</code> folder, and paste the executable there.</li>
    </ol>
  </div>
</div>

<div class="step-box avoid-break">
  <div class="step-pill">Step 2.2</div>
  <div class="step-body">
    <h3>Create a Convenient Desktop Shortcut</h3>
    <p>To launch the viewer with one click at any time:</p>
    <ol>
      <li>Right-click <code>3D Model Viewer 1.0.0.exe</code>.</li>
      <li>On Windows 11, click <strong>Show more options</strong> &rarr; click <strong>Send to</strong> &rarr; select <strong>Desktop (create shortcut)</strong>.</li>
      <li>On Windows 10, click <strong>Send to</strong> &rarr; select <strong>Desktop (create shortcut)</strong>.</li>
      <li>A convenient icon will now appear on your Windows desktop.</li>
    </ol>
  </div>
</div>

<div class="page-break"></div>

<!-- SECTION 3: WINDOWS DEFENDER APPROVAL -->
<h1>Part 3: First-Time Launch & Windows Approval</h1>

<h2>3.1 Double-Click to Launch</h2>
<p>
Double-click the <code>3D Model Viewer 1.0.0.exe</code> file on your desktop or in your folder.
</p>

<h2>3.2 Handling Microsoft Defender SmartScreen</h2>
<p>
When launching for the very first time on a Windows PC, Microsoft Defender SmartScreen may display an alert window stating:
<br>
<em>"Windows protected your PC — Microsoft Defender SmartScreen prevented an unrecognized app from starting."</em>
</p>

<div class="callout callout-warning avoid-break">
  <strong>Why Does This Appear?</strong><br>
  This application is an internal, specialized engineering tool distributed directly to authorized clients rather than through the consumer Microsoft Store. It is completely safe, clean, and contains zero adware or telemetry.
</div>

<div class="step-box avoid-break">
  <div class="step-pill">Action</div>
  <div class="step-body">
    <h3>How to Approve in 2 Clicks:</h3>
    <ol>
      <li>In the blue SmartScreen popup window, click the small underlined text that reads: <strong>"More info"</strong>.</li>
      <li>A new button will appear in the bottom-right corner labeled: <strong>"Run anyway"</strong>.</li>
      <li>Click <strong>"Run anyway"</strong>.</li>
    </ol>
    <p style="font-size: 8pt; color: #475569; margin-top: 4px;">
      <em>Windows remembers your approval. You will not be prompted again on future launches.</em>
    </p>
  </div>
</div>

<h2>3.3 The Initialization Screen</h2>
<p>
Once approved, a sleek dark startup screen will appear with the blue <strong>3D</strong> badge and the status message:
<br>
<code>Checking machine license authentication...</code>
<br>
The internal offline conversion engine takes 1 to 2 seconds to initialize silently in the background.
</p>

<!-- SECTION 4: LOGIN AND LICENSING -->
<h1>Part 4: Setting Up Your Machine License (Login)</h1>

<p>
To ensure compliant deployment, the 3D Model Viewer utilizes a secure, hardware-bound machine authentication system. You do not need to memorize a username or password. Your workstation is authorized via a cryptographic license key issued by your Administrator.
</p>

<div class="callout callout-info avoid-break">
  <strong>Client Rule:</strong> Licenses are generated exclusively by your Software Administrator. Your application extracts your hardware parameters so the Administrator can generate your signed key.
</div>

<div class="step-box avoid-break">
  <div class="step-pill">Step 4.1</div>
  <div class="step-body">
    <h3>The License Window Appears</h3>
    <p>On your first launch, the <strong>Software License Authentication Gate</strong> opens automatically. It displays your machine's hardware parameters (MAC Address, System UUID, Motherboard Serial, BIOS Serial, and Disk Serials).</p>
  </div>
</div>

<div class="step-box avoid-break">
  <div class="step-pill">Step 4.2</div>
  <div class="step-body">
    <h3>Download Your Machine Request File</h3>
    <p>Click the blue button labeled <strong>"Download Machine Request (.txt)"</strong>. The application generates a text file formatted like this:</p>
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

<div class="step-box avoid-break">
  <div class="step-pill">Step 4.3</div>
  <div class="step-body">
    <h3>Send the File to Your Administrator</h3>
    <p>Open your <strong>Downloads</strong> folder and locate the generated file: <code>machine_request_&lt;YourMAC&gt;.txt</code>. Email or message this file to your Software Administrator.</p>
  </div>
</div>

<div class="step-box avoid-break">
  <div class="step-pill">Step 4.4</div>
  <div class="step-body">
    <h3>Receive Your Official License Key</h3>
    <p>Your Administrator will provide your signed license key. This may arrive as a text string or as an attached license file (e.g. <code>license.lic</code>).</p>
  </div>
</div>

<div class="step-box avoid-break">
  <div class="step-pill">Step 4.5</div>
  <div class="step-body">
    <h3>Enter and Activate Your Key</h3>
    <p>Return to the 3D Model Viewer window:</p>
    <ul>
      <li>The <strong>License Key</strong> box is empty and ready for your input.</li>
      <li><strong>Method A:</strong> Copy the text key from your administrator and paste it into the empty License Key box.</li>
      <li><strong>Method B:</strong> Or click <strong>"Upload License File"</strong> and choose the <code>.lic</code> file received from your administrator.</li>
      <li>Click the green button labeled <strong>"Activate License"</strong>.</li>
    </ul>
  </div>
</div>

<div class="step-box avoid-break">
  <div class="step-pill">Step 4.6</div>
  <div class="step-body">
    <h3>Instant Application Unlock</h3>
    <p>A green notification will appear: <em>"License activated! 3D Model Viewer is now unlocked."</em> The license modal closes, the top header displays <code>[✔ License Active (365d)]</code>, and the main 3D workspace opens.</p>
  </div>
</div>

<div class="page-break"></div>

<!-- SECTION 5: HOW TO USE THE APP -->
<h1>Part 5: How to Use the App (Step-by-Step)</h1>

<p>
Once unlocked, the application presents an intuitive, clutter-free workspace:
</p>

<div class="image-box avoid-break">
  <img src="data:image/jpeg;base64,{b64_viewer}" alt="3D Model Viewer Interface Overview" />
  <div class="image-caption">Figure 5.1: The 3D Model Viewer Main Stage showing Viewport, Navigation Cube, and Control Sidebar.</div>
</div>

<h2>5.1 Step 1: Importing Your 3D File</h2>
<ol>
  <li>In the center of the screen, you will see a large dashed upload area with a cloud icon.</li>
  <li><strong>Drag-and-Drop:</strong> Simply drag any 3D file from Windows File Explorer and drop it onto the dashed box.</li>
  <li><strong>Or Browse:</strong> Click <strong>"Select 3D Files"</strong> to choose a file using standard Windows Explorer.</li>
  <li>The file will appear in your upload queue with a green format badge (e.g. <code>STEP</code>, <code>STL</code>) and its file size.</li>
  <li>Click the green button: <strong>"Convert & View Models"</strong>.</li>
  <li>A progress bar will show the conversion status. The model will appear in the 3D viewport, centered and rendered with studio lighting!</li>
</ol>

<h2>5.2 Supported File Formats Table</h2>
<table>
  <thead>
    <tr>
      <th>Extension</th>
      <th>File Type</th>
      <th>Common Origin</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>.step</code>, <code>.stp</code></td>
      <td>STEP Solid CAD Model</td>
      <td>Universal export from SolidWorks, Inventor, CATIA, Fusion 360, PTC Creo.</td>
    </tr>
    <tr>
      <td><code>.stl</code></td>
      <td>Stereolithography Mesh</td>
      <td>3D printing slicers, scan models, rapid prototyping geometry.</td>
    </tr>
    <tr>
      <td><code>.sldprt</code></td>
      <td>SolidWorks Native Part</td>
      <td>Direct mechanical engineering files created in Dassault SolidWorks.</td>
    </tr>
    <tr>
      <td><code>.igs</code>, <code>.iges</code></td>
      <td>IGES Surface Geometry</td>
      <td>Standard interchange for automotive, aerospace, and tooling CAD models.</td>
    </tr>
    <tr>
      <td><code>.dxf</code></td>
      <td>AutoCAD Drawing Format</td>
      <td>2D/3D architectural elevations, CNC cutting profiles, mechanical plans.</td>
    </tr>
    <tr>
      <td><code>.obj</code>, <code>.3mf</code>, <code>.ply</code>, <code>.fbx</code>, <code>.dae</code>, <code>.wrl</code></td>
      <td>Polygon 3D Meshes</td>
      <td>Visual rendering, architectural models, 3D manufacturing, scan clouds.</td>
    </tr>
  </tbody>
</table>

<h2>5.3 Step 2: Navigating and Inspecting the Model</h2>
<table>
  <thead>
    <tr>
      <th>Goal</th>
      <th>Mouse Action</th>
      <th>Result in 3D Viewport</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Rotate / Orbit</strong></td>
      <td><strong>Left-Click + Hold + Drag</strong></td>
      <td>Rotates the 3D model in full 360° space around its center.</td>
    </tr>
    <tr>
      <td><strong>Pan / Move</strong></td>
      <td><strong>Right-Click + Hold + Drag</strong> (or <strong>Shift + Left-Click</strong>)</td>
      <td>Slides the camera up, down, left, or right across the screen.</td>
    </tr>
    <tr>
      <td><strong>Zoom In / Out</strong></td>
      <td><strong>Scroll Mouse Wheel Up / Down</strong></td>
      <td>Moves camera closer to inspect fine details or zooms out for full view.</td>
    </tr>
  </tbody>
</table>

<div class="page-break"></div>

<h2>5.4 Step 3: Using the Navigation Cube (ViewCube)</h2>
<p>
Look at the top-right corner of the 3D screen. You will see an interactive 3D cube:
</p>
<ul>
  <li><strong>Click Any Face:</strong> Clicking <strong>FRONT</strong>, <strong>BACK</strong>, <strong>TOP</strong>, <strong>BOTTOM</strong>, <strong>LEFT</strong>, or <strong>RIGHT</strong> snaps the camera to that exact elevation.</li>
  <li><strong>Directional Arrows (<code>&uarr;</code>, <code>&darr;</code>, <code>&larr;</code>, <code>&rarr;</code>):</strong> Rotates the model in 90-degree steps.</li>
  <li><strong>Home Button (<code>🏠 Home</code>):</strong> Located directly below the cube. If you zoom too far in or lose your place, click <strong>Home</strong> to instantly re-center the model in the default isometric view.</li>
</ul>

<h2>5.5 Step 4: Exploring the 9 Visual Styles</h2>
<p>
In the right sidebar under <strong>Visual Style</strong>, click the <strong>Display Mode</strong> dropdown. You can switch between 9 modes:
</p>

<div class="two-col avoid-break">
  <div style="border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; background: #ffffff;">
    <strong>1. Shaded (Default)</strong>
    <p style="font-size: 8pt; margin: 2px 0 0 0;">Smooth realistic surfaces with studio reflections. Best for general inspection.</p>
  </div>
  <div style="border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; background: #ffffff;">
    <strong>2. Shaded with Hidden Edges</strong>
    <p style="font-size: 8pt; margin: 2px 0 0 0;">Solid surfaces with translucent internal outlines showing inner construction.</p>
  </div>
  <div style="border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; background: #ffffff;">
    <strong>3. Shaded with Visible Edges Only</strong>
    <p style="font-size: 8pt; margin: 2px 0 0 0;">Solid model with crisp dark contour outlines. Gives a clean CAD drafting look.</p>
  </div>
  <div style="border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; background: #ffffff;">
    <strong>4. Wireframe</strong>
    <p style="font-size: 8pt; margin: 2px 0 0 0;">Transparent polygon cage. Shows geometric triangles and vertex structure.</p>
  </div>
  <div style="border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; background: #ffffff;">
    <strong>5. X-Ray (Translucent Glass)</strong>
    <p style="font-size: 8pt; margin: 2px 0 0 0;">Cyan glass appearance. <strong>Best feature:</strong> Reveals internal holes, bores, and hollow chambers!</p>
  </div>
  <div style="border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; background: #ffffff;">
    <strong>6. Sketchy & Conceptual</strong>
    <p style="font-size: 8pt; margin: 2px 0 0 0;">Warm hand-drawn pencil style (Sketchy) or high-contrast faceted technical drafting (Conceptual).</p>
  </div>
</div>

<h2>5.6 Step 5: Automated Turntable Revolve</h2>
<p>
Want to demonstrate or examine the model hands-free?
</p>
<ol>
  <li>In the right sidebar, click the green button: <strong>"Start Revolve"</strong>. The model spins smoothly.</li>
  <li>To pause the spin at any angle, click <strong>"Stop Revolve"</strong>.</li>
  <li>You can choose the rotation axis (<strong>Y</strong> for horizontal turntable, <strong>X</strong> for vertical flip) and tune the speed slider.</li>
</ol>

<h2>5.7 Step 6: Downloading Your Converted 3D File (GLB Export)</h2>
<p>
Need to share the 3D model with a customer, add it to a PowerPoint presentation, or view it on a phone?
</p>
<ul>
  <li>Click the green button: <strong>"Download GLB"</strong> in the sidebar.</li>
  <li>The viewer instantly exports an optimized <code>.glb</code> file to your computer.</li>
  <li>This file opens in standard Windows 3D Viewer or any web-based 3D platform without needing CAD software!</li>
</ul>

<h2>5.8 Step 7: Converting Your Next Model</h2>
<p>
When you are ready to view another file, simply click the bottom button in the sidebar labeled: <strong>"Convert Another"</strong>. The 3D canvas resets cleanly and returns you to the upload screen.
</p>

<!-- SECTION 6: CLIENT TROUBLESHOOTING -->
<h1>Part 6: Quick Client Troubleshooting & FAQ</h1>

<table>
  <thead>
    <tr>
      <th style="width: 30%;">Question / Issue</th>
      <th style="width: 70%;">Simple Solution</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Windows shows a blue SmartScreen warning</strong></td>
      <td>Click <strong>"More info"</strong> &rarr; click <strong>"Run anyway"</strong>. This is standard for proprietary corporate tools.</td>
    </tr>
    <tr>
      <td><strong>The 3D canvas is empty or gray</strong></td>
      <td>Click <strong>"Convert Another"</strong> in the bottom-right sidebar. This resets the viewer cache and opens the file upload dropzone.</td>
    </tr>
    <tr>
      <td><strong>Where do I get my license key?</strong></td>
      <td>In the license window, click <strong>"Download Machine Request (.txt)"</strong> and email that file to your software Administrator.</td>
    </tr>
    <tr>
      <td><strong>How do I see inside a hollow part?</strong></td>
      <td>In the sidebar under <strong>Visual Style</strong>, change the Display Mode to <strong>X-Ray</strong>. The outer walls become transparent!</td>
    </tr>
    <tr>
      <td><strong>Can I convert multiple files at once?</strong></td>
      <td>Yes! Drag and drop multiple files into the upload zone. The viewer converts them all in batch.</td>
    </tr>
  </tbody>
</table>

<!-- SECTION 7: SUPPORT -->
<h1>Part 7: Help Desk & Support Contact</h1>
<p>
If you require assistance, additional license keys, or technical guidance, please reach out to our dedicated support desk:
</p>

<div class="avoid-break" style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 8px; padding: 12px 16px;">
  <p style="margin-bottom: 4px;"><strong>Support Desk:</strong> 3D Model Viewer Technical Support</p>
  <p style="margin-bottom: 4px;"><strong>Administrator Email:</strong> <code>admin@modelviewer.internal</code> / <code>support@modelviewer.internal</code></p>
  <p style="margin-bottom: 4px;"><strong>Software Executable:</strong> <code>3D Model Viewer 1.0.0.exe</code> (Portable Edition)</p>
  <p style="margin-bottom: 0;"><strong>Compatibility:</strong> Windows 10 &bull; Windows 11 (64-Bit)</p>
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

