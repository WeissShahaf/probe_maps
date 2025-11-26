#!/usr/bin/env python3
"""
Create dual-sided ASSY-325D-F8 variants from single-sided ASSY-350-F8 probes.
"""

import json
import os
from pathlib import Path
import shutil

# Base paths
base_path = Path(r"H:\Gdrive\rentAspike\My Drive\probeinterface\probe_maps\probe_maps")
probe_lib = base_path / "probe_library"

# F8 variants to create
f8_variants = ["F8-0", "F8-1", "F8-2"]

for variant in f8_variants:
    # Source: ASSY-350 single-sided probe
    source_folder = probe_lib / f"ASSY-350-{variant}"
    source_json = source_folder / f"ASSY-350-{variant}.json"

    # Destination: ASSY-325D dual-sided probe
    dest_folder = probe_lib / f"ASSY-325D-{variant}"
    dest_json = dest_folder / f"ASSY-325D-{variant}.json"

    if not source_json.exists():
        print(f"Warning: {source_json} does not exist, skipping...")
        continue

    # Read the source JSON
    with open(source_json, 'r') as f:
        data = json.load(f)

    # Create dual-sided version (ProbeGroup with 2 Probe objects)
    if "probes" in data and len(data["probes"]) == 1:
        # Get the original probe
        original_probe = data["probes"][0]

        # Create back side (copy of original)
        back_probe = original_probe.copy()

        # Keep the same contact positions for both sides
        # The script will handle the y-coordinate offset based on side

        # Create ProbeGroup with front and back
        dual_sided_data = {
            "specification": data["specification"],
            "version": data["version"],
            "probes": [
                original_probe,  # Front side
                back_probe       # Back side
            ]
        }

        # Create destination folder
        dest_folder.mkdir(exist_ok=True)

        # Write the new JSON
        with open(dest_json, 'w') as f:
            json.dump(dual_sided_data, f, indent=4)

        print(f"Created: {dest_json}")
    else:
        print(f"Warning: {source_json} has unexpected structure, skipping...")

print("\nDual-sided ASSY-325D-F8 variants created successfully!")
print(f"Created folders in: {probe_lib}")
