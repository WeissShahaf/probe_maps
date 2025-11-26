## Critical Paths and Files

### Main Data Processing Script
- **Location**: `H:\Gdrive\rentAspike\My Drive\probeinterface\probe_maps\probe_maps\extract_dual_sided_probes.py`
- **Purpose**: Extracts probe contact and contour data with Z-coordinate calculation for dual-sided probes
- **Key Features**:
  - Identifies dual-sided probes (with "325D-" pattern)
  - Calculates Z coordinates based on shank thickness from database
  - Front side: Z = +thickness/2, Back side: Z = -thickness/2
  - Processes 170 probes including 7 dual-sided ones

### Shank Thickness Database
- **Location**: `H:\Gdrive\rentAspike\My Drive\probeinterface\probe_maps\ProbesDataBase_2Dshanks_2025.csv`
- **Purpose**: Contains shank thickness data for all probe types
- **Key Columns**:
  - `part`: Probe part name
  - `shank_thickness_um`: Thickness in micrometers
- **Dual-sided entries**: Identified by "double" suffix (e.g., H7double, E-1double, H10double)
- **Thickness for dual-sided probes**: 30 µm

### Probe Library
- **Location**: `H:\Gdrive\rentAspike\My Drive\probeinterface\probe_maps\probe_maps\probe_library`
- **Contents**: 170 probe folders with JSON files in probeinterface format v0.2.26
- **Dual-sided probes** (7 total with 128 contacts each):
  1. ASSY-325D-E-1
  2. ASSY-325D-E-2
  3. ASSY-325D-F
  4. ASSY-325D-H10
  5. ASSY-325D-H7
  6. ASSY-325D-P-1
  7. ASSY-325D-P-2

### Output Files
- **probe_contacts.xlsx**:
  - Location: `H:\Gdrive\rentAspike\My Drive\probeinterface\probe_maps\probe_maps\probe_contacts.xlsx`
  - Columns: contact_ids, x, y, z, contact_shapes, width, height, shank_ids, side
  - One sheet per probe (170 sheets total)

- **probe_contours.xlsx**:
  - Location: `H:\Gdrive\rentAspike\My Drive\probeinterface\probe_maps\probe_maps\probe_contours.xlsx`
  - Columns: x, y
  - 2D probe outlines (one sheet per probe)

### Side Column Values
- **None** (empty): Regular single-sided probes
- **"front"**: Front side of dual-sided probe (Z = +15 µm)
- **"back"**: Back side of dual-sided probe (Z = -15 µm)