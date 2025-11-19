#!/usr/bin/env python3
"""
Fix ASSY-325D-F8 variants to be single-sided (not dual-sided).
Copy from ASSY-350-F8 single-sided probes.
"""

import json
import shutil
from pathlib import Path

# Base paths
base_path = Path(r"H:\Gdrive\rentAspike\My Drive\probeinterface\probe_maps\probe_maps")
probe_lib = base_path / "probe_library"

# F8 variants to fix
f8_variants = ["F8-0", "F8-1", "F8-2"]

for variant in f8_variants:
    # Source: ASSY-350 single-sided probe
    source_folder = probe_lib / f"ASSY-350-{variant}"
    source_json = source_folder / f"ASSY-350-{variant}.json"

    # Destination: ASSY-325D single-sided probe (NOT dual-sided!)
    dest_folder = probe_lib / f"ASSY-325D-{variant}"
    dest_json = dest_folder / f"ASSY-325D-{variant}.json"

    if not source_json.exists():
        print(f"Warning: {source_json} does not exist, skipping...")
        continue

    # Read the source JSON
    with open(source_json, 'r') as f:
        data = json.load(f)

    # Keep it as single-sided (just one probe, not ProbeGroup)
    # Just save the same structure with the new name

    # Create destination folder
    dest_folder.mkdir(exist_ok=True)

    # Write the single-sided JSON
    with open(dest_json, 'w') as f:
        json.dump(data, f, indent=4)

    print(f"Created single-sided: {dest_json}")

print("\nSingle-sided ASSY-325D-F8 variants created successfully!")
print(f"Total probes created: {len(f8_variants)}")
