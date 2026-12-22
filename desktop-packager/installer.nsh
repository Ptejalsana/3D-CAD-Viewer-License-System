!macro customInstall
  ; Ensure target directories exist for persistent user-data
  CreateDirectory "$APPDATA\3D Model Viewer"
  CreateDirectory "$APPDATA\3D Model Viewer\backend-data"
  CreateDirectory "$APPDATA\3d-model-viewer"
  CreateDirectory "$APPDATA\3d-model-viewer\backend-data"
  ; Clean up any bundled/stale license files from previous installations
  Delete "$INSTDIR\resources\bin\license.lic"
  Delete "$INSTDIR\resources\license.lic"
!macroend
