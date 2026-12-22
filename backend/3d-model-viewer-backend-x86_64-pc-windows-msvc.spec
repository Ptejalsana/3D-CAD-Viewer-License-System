# -*- mode: python ; coding: utf-8 -*-
import os
import sys
from PyInstaller.utils.hooks import collect_all

block_cipher = None

added_files = [
    ('license_engine.py', '.'),
    ('license_db.py', '.'),
    ('routers', 'routers'),
]

for optional_file in ['ed25519_public_key.pem', 'public_key.pem']:
    if os.path.exists(optional_file):
        added_files.append((optional_file, '.'))

cq_datas, cq_binaries, cq_hidden = collect_all('cadquery')
ocp_datas, ocp_binaries, ocp_hidden = collect_all('OCP')
cqo_datas, cqo_binaries, cqo_hidden = collect_all('cadquery_ocp')

all_datas = added_files + cq_datas + ocp_datas + cqo_datas
all_binaries = cq_binaries + ocp_binaries + cqo_binaries
all_hidden = [
    'flask',
    'flask_cors',
    'psycopg2',
    'psycopg2.extras',
    'cryptography',
    'cryptography.hazmat.primitives',
    'cryptography.hazmat.primitives.hashes',
    'cryptography.hazmat.primitives.asymmetric',
    'cryptography.hazmat.primitives.asymmetric.ed25519',
    'cryptography.hazmat.primitives.asymmetric.rsa',
    'cryptography.hazmat.primitives.asymmetric.padding',
    'cryptography.hazmat.primitives.serialization',
    'trimesh',
    'ezdxf',
    'cadquery',
    'OCP',
    'routers.dae_to_glb_converter',
    'routers.dxf_to_glb_converter',
    'routers.fbx_to_glb_converter',
    'routers.igs_to_obj_converter',
    'routers.obj_to_glb_converter',
    'routers.ply_to_glb_converter',
    'routers.sldprt_to_step_converter',
    'routers.step_to_obj_converter',
    'routers.stl_to_glb_converter',
    'routers.threemf_to_glb_converter',
    'routers.wrl_to_glb_converter_blender',
    'license_engine',
    'license_db',
] + cq_hidden + ocp_hidden + cqo_hidden

a = Analysis(
    ['app.py'],
    pathex=['.'],
    binaries=all_binaries,
    datas=all_datas,
    hiddenimports=all_hidden,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='3d-model-viewer-backend-x86_64-pc-windows-msvc',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
