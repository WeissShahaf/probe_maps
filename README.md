# probe_maps
this repo holds an updated archive of probe maps for cambridge neurtech probes. for use in probe interface format



## probe_contacts.xlsx contains a sheet per probe, each site is noted as a row, with the following columns:
- contact_ids	x	y	z	contact_shapes	width	height	shank_ids	side
contact_ids	x	y	z	contact_shapes	width	height	shank_ids	side

<img width="684" height="341" alt="image" src="https://github.com/user-attachments/assets/a6a1af11-0daf-47f2-8b83-808b6e1e0259" />

## probe_contours.xlsx contains a sheet per probe, each site is noted as a row, with the following columns:
x	y

<img width="129" height="161" alt="image" src="https://github.com/user-attachments/assets/d2791081-572d-4f2a-8388-34b260f8f04a" />


# Probe Data Extraction Script Usage

## Overview
The `extract_dual_sided_probes.py` script processes probe JSON files in probeinterface format and generates Excel files with contact coordinates and contours. It automatically detects dual-sided probes and calculates proper Z-coordinates based on shank thickness.

## Features
- **Automatic dual-sided probe detection** using multiple methods
- **Z-coordinate calculation** from shank thickness database
- **Flexible command-line interface** for different probe libraries
- **Comprehensive logging** with detailed processing information

## Installation

### Requirements
- Python 3.11 or higher
- Dependencies: probeinterface, pandas, openpyxl

### Install Dependencies
```bash
# Using pip
py -3.11 -m pip install -r requirements.txt

# Or using UV (if configured)
uv sync
uv run python .\export_cambridgeneurotech_library.py
```

## Usage

### Basic Usage (with defaults)
```bash
py -3.11 extract_dual_sided_probes.py
```

### Custom Probe Library
```bash
py -3.11 extract_dual_sided_probes.py --library "C:\path\to\probe_library"
```

### Custom Database and Output
```bash
py -3.11 extract_dual_sided_probes.py \
    --library "C:\custom\probe_library" \
    --database "C:\custom\database.csv" \
    --output "C:\custom\output"
```

### Verbose Logging
```bash
py -3.11 extract_dual_sided_probes.py --verbose
```

## Command-Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--library` | Path to probe library folder with JSON files | `probe_library` subfolder |
| `--database` | Path to shank thickness CSV database | `ProbesDataBase_2Dshanks_2025.csv` |
| `--output` | Output directory for Excel files | Current directory |
| `--verbose` | Enable detailed debug logging | False |

## Dual-Sided Probe Detection

The script uses multiple methods to detect dual-sided probes:

1. **Primary**: Multiple probe objects in JSON (most reliable)
2. **Secondary**: Connector naming pattern (e.g., "325D")
3. **Tertiary**: Database lookup for "double" suffix

## Z-Coordinate Calculation

For dual-sided probes with known shank thickness:
- **Front side**: Z = +thickness/2
- **Back side**: Z = -thickness/2

Example: 30 µm thickness
- Front: Z = +15 µm
- Back: Z = -15 µm

## Output Files

### probe_contacts.xlsx
- One sheet per probe
- Columns: contact_ids, x, y, z, contact_shapes, width, height, shank_ids, side
- Side values: None (regular), "front", or "back"

### probe_contours.xlsx
- One sheet per probe
- Columns: x, y
- 2D probe outlines

## Examples

### Process Different Probe Library
```bash
# Process Cambridge NeuroTech probes
py -3.11 extract_dual_sided_probes.py --library "probe_library\cambridge"

# Process custom probes
py -3.11 extract_dual_sided_probes.py --library "D:\custom_probes"
```

### Use Different Database
```bash
# Use updated database
py -3.11 extract_dual_sided_probes.py \
    --database "ProbesDataBase_3Dshanks_2025.csv"
```

### Change Output Location
```bash
# Save to specific folder
py -3.11 extract_dual_sided_probes.py \
    --output "D:\analysis\probe_data"
```

## Troubleshooting

### Missing Shank Thickness
If you see warnings about missing shank thickness:
1. Check if probe type exists in database CSV
2. Verify "double" suffix for dual-sided entries
3. Add missing entries to database

### Detection Issues
If dual-sided probes aren't detected:
1. Check JSON structure (should have 2 probe objects)
2. Verify naming convention (D in connector)
3. Check database for "double" entries

### Excel Write Errors
If Excel files fail to write:
1. Close any open Excel files
2. Ensure write permissions
3. Check disk space

## Database Format

The shank thickness CSV should have columns:
- `part`: Probe part name (e.g., "H7double")
- `shank_thickness_um`: Thickness in micrometers

Example:
```csv
part,shank_thickness_um
H7double,30
E-1double,30
P-1double,30
```

## Extending the Script

To add custom detection logic, modify the `_is_dual_sided()` method:
```python
def _is_dual_sided(self, folder_name: str, json_data: Dict = None) -> bool:
    # Add your custom detection logic here
    pass
```

## Support

For issues or questions:
1. Check the logs for detailed error messages
2. Use `--verbose` flag for debug information
3. Verify input file formats
4. Ensure all dependencies are installed
