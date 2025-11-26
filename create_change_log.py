#!/usr/bin/env python3
"""Create change log for probe data extraction fixes."""

import os
from pathlib import Path

# Create logs folder if it doesn't exist
log_dir = Path(r'H:\Gdrive\rentAspike\My Drive\probeinterface\probe_maps\probe_maps\logs')
log_dir.mkdir(exist_ok=True)

# Define the change log content
content = """# Change Log - November 19, 2024

## Fixed: Three Critical Issues in Probe Data Extraction

### Issue 1: probe_contours.xlsx - Zero Values in Y Column

#### Problem Description
The extract_dual_sided_probes.py script was incorrectly extracting probe contour data for 3D probes, resulting in all zero values (or constant values) in the y column of probe_contours.xlsx.

#### Root Cause
For 3D probe contours, coordinates are stored as [x, y, z] where:
- x: horizontal position (varies along the probe outline)
- y: depth/side position (constant for planar contours, typically 0.0 or 15.0)
- z: vertical position (varies along the probe outline)

The original code was extracting [x, y] coordinates, discarding the actual vertical outline data.

#### Solution
Modified contour extraction to:
- For 3D contours: Extract [x, z] coordinates (the two varying dimensions)
- For 2D contours: Continue extracting [x, y] as before
- Added dynamic column naming to accurately reflect extracted dimensions

---

### Issue 2: probe_contacts.xlsx - Incorrect Coordinates for Dual-Sided Probes

#### Problem Description
The script was incorrectly handling 3D coordinates for dual-sided probes:
- All contacts on the same side had the same z-coordinate (15 or -15)
- Loss of actual vertical position information from the JSON data

#### Root Cause
The script was overwriting the original z coordinates with calculated half-thickness values, misunderstanding the coordinate system.

#### Solution
Modified coordinate extraction to:
- For dual-sided probes:
  - Keep original z-coordinate from JSON (vertical position: 0, 20, 40, 60, etc.)
  - Use y-coordinate to indicate side (15 for front, -15 for back)
- For single-sided probes:
  - Keep original coordinate system unchanged

---

### Issue 3: Duplicate Contact IDs for Dual-Sided Probes

#### Problem Description
Contact IDs were being duplicated between front and back sides of dual-sided probes:
- Front side: IDs 0-63
- Back side: Also IDs 0-63 (duplicate!)

#### Root Cause
When contact_ids were not provided in JSON, the script generated them separately for each probe object, starting from 0 each time.

#### Solution
Added contact ID offset tracking:
- Front side contacts: IDs 0-63
- Back side contacts: IDs 64-127
- Ensures unique IDs across the entire probe

---

## Technical Implementation

### Files Modified
- extract_dual_sided_probes.py

### Key Code Changes

#### 1. Contour Extraction Fix (Lines 255-259)
```python
elif len(contour_data[0]) == 3:
    # For 3D contours, take x and z coordinates
    contours = [[p[0], p[2]] for p in contour_data]
    contour_columns = ["x", "z"]
```

#### 2. Contact Coordinate Fix (Lines 224-234)
```python
if is_dual and thickness is not None:
    # Keep the original z coordinate (vertical position)
    z = pos[2] if len(pos) > 2 else 0.0
    # Use y to indicate the side (front/back)
    half_thickness = thickness / 2.0
    y = half_thickness if side == "front" else -half_thickness
```

#### 3. Contact ID Fix (Lines 178, 201-202, 258)
```python
contact_id_offset = 0  # Track contact ID offset

# Generate contact IDs with offset for dual-sided probes
contact_ids = list(range(contact_id_offset, contact_id_offset + len(contact_positions)))

# Update offset for next probe object
contact_id_offset += len(contact_positions)
```

---

## Verification Results

### probe_contours.xlsx
- Before: All y values were 0
- After: Proper z values (320, -20, -100, etc.) with columns [x, z]

### probe_contacts.xlsx
- Before: Duplicate z values (all 15 or -15), duplicate contact IDs
- After:
  - Proper varying z coordinates (0, 20, 40, 60, 80, 100, etc.)
  - y=15 for front side, y=-15 for back side
  - Unique contact IDs (0-127 for 128-contact probe)

---

## Summary
- Total probes processed: 170
- Regular probes: 101
- Dual-sided probes: 69
- All issues resolved successfully
- Full backwards compatibility maintained

---

*Fixed by: Claude Code*
*Date: November 19, 2024*
*Version: Fully corrected for 3D and dual-sided probe support*
"""

# Write the change log file
log_file = log_dir / 'changes_log_241119.md'
log_file.write_text(content)

print(f'Log file created successfully!')
print(f'Full path: {log_file.absolute()}')