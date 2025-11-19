#!/usr/bin/env python3
"""
Extract probe contact and contour data from JSON files with proper Z-coordinate calculation
for dual-sided probes based on shank thickness from database.

Output:
    - probe_contacts.xlsx: Contact coordinates with Z based on shank thickness
    - probe_contours.xlsx: 2D contours for each probe
"""

import argparse
import json
import logging
import re
import socket
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def get_base_path() -> Path:
    """
    Get the correct base path based on computer name.

    Returns:
        Path to the probeinterface/probe_maps directory
    """
    computer_name = socket.gethostname()

    if computer_name == "M-01699":
        base_path = Path(r"G:\My Drive\probeinterface\probe_maps")
    elif computer_name == "D-01643":
        base_path = Path(r"H:\Gdrive\rentAspike\My Drive\probeinterface\probe_maps")
    else:
        # Default to current directory if unknown computer
        logger.warning(f"Unknown computer: {computer_name}. Using current directory.")
        base_path = Path.cwd()

    logger.info(f"Computer: {computer_name}, Base path: {base_path}")
    return base_path


class ProbeDataExtractor:
    """Extract probe data and calculate proper Z coordinates for dual-sided probes."""

    def __init__(
        self,
        library_path: Path,
        database_path: Path,
        output_dir: Path
    ):
        """Initialize extractor with paths."""
        self.library_path = library_path
        self.database_path = database_path
        self.output_dir = output_dir

        # Load shank thickness and length database
        self.shank_database, self.length_database = self._load_database()
        logger.info(f"Loaded database with {len(self.shank_database)} thickness entries")
        logger.info(f"Loaded database with {len(self.length_database)} length entries")

    def _load_database(self) -> Tuple[Dict[str, float], Dict[str, float]]:
        """Load shank thickness and length from CSV database."""
        df = pd.read_csv(self.database_path)

        # Create lookup dictionaries for shank thickness and length
        thickness_dict = {}
        length_dict = {}

        for _, row in df.iterrows():
            part_name = row["part"]
            thickness = row["shank_thickness_um"]
            # Note: typo in column name "lenght" instead of "length"
            length = row["shank_lenght_mm"] if pd.notna(row["shank_lenght_mm"]) else None

            # Store various name formats for matching
            thickness_dict[part_name] = thickness
            if length is not None:
                length_dict[part_name] = length

            # Also store without 'double' suffix for matching
            if "double" in part_name.lower():
                base_name = part_name.replace("double", "").strip()
                thickness_dict[base_name] = thickness
                if length is not None:
                    length_dict[base_name] = length

        return thickness_dict, length_dict

    def _get_probe_type_from_folder(self, folder_name: str) -> str:
        """
        Extract probe type from folder name.
        Examples:
            ASSY-325D-H7 -> H7
            ASSY-325D-E-1 -> E-1
            ASSY-325D-P-2 -> P-2
        """
        parts = folder_name.split("-")
        # For names like ASSY-325D-E-1, take last 2 parts if last is digit
        if len(parts) >= 2 and parts[-1].isdigit():
            return "-".join(parts[-2:])
        # For names like ASSY-325D-H7, take last part
        elif len(parts) >= 1:
            return parts[-1]
        return folder_name

    def _get_shank_thickness(self, probe_name: str) -> Optional[float]:
        """Get shank thickness for a probe from database."""
        # Try exact match first
        if probe_name in self.shank_database:
            return self.shank_database[probe_name]

        # Extract probe type and try to match
        probe_type = self._get_probe_type_from_folder(probe_name)

        # For 325D dual-sided probes, try with 'double' suffix
        if "325D" in probe_name:
            double_name = f"{probe_type}double"
            if double_name in self.shank_database:
                return self.shank_database[double_name]

        # Try without suffix for regular probes
        if probe_type in self.shank_database:
            return self.shank_database[probe_type]

        return None

    def _get_shank_length(self, probe_name: str) -> Optional[float]:
        """Get shank length for a probe from database."""
        # Try exact match first
        if probe_name in self.length_database:
            return self.length_database[probe_name]

        # Extract probe type and try to match
        probe_type = self._get_probe_type_from_folder(probe_name)

        # For 325D dual-sided probes, try with 'double' suffix
        if "325D" in probe_name:
            double_name = f"{probe_type}double"
            if double_name in self.length_database:
                return self.length_database[double_name]

        # Try without suffix for regular probes
        if probe_type in self.length_database:
            return self.length_database[probe_type]

        return None

    def _is_dual_sided(self, folder_name: str, json_data: Dict = None) -> bool:
        """
        Check if probe is dual-sided.

        Dual-sided probes are ONLY those with "325D" in the connector name.
        These probes have:
        - Multiple probe objects in JSON (2 objects = front and back)
        - "325D" in the folder name (e.g., ASSY-325D-E-1)

        Note: The database entries for "double" probes (E-1double, H7double, etc.)
        are specific to the 325D series only.
        """
        # Only 325D series probes are dual-sided
        # Check for "325D" in the connector name
        if "325D" in folder_name:
            # Verify with JSON structure if available
            if json_data and "probes" in json_data:
                if len(json_data["probes"]) > 1:
                    return True
            # Even without JSON data, 325D probes are dual-sided
            return True

        return False

    def _parse_json_probe(self, json_path: Path) -> Tuple[List[Dict], List[List], Dict]:
        """Parse probe JSON file and return contacts, contours, and metadata.

        Note: Dual-sided probes are stored as ProbeGroup objects in probeinterface,
        containing multiple Probe objects (one for each side). The JSON structure
        reflects this with multiple entries in the 'probes' array.
        """
        with open(json_path, "r") as f:
            data = json.load(f)

        if data.get("specification") != "probeinterface":
            raise ValueError(f"Invalid specification in {json_path}")

        probe_name = json_path.stem
        # Pass JSON data for better dual-sided detection
        is_dual = self._is_dual_sided(probe_name, data)
        thickness = self._get_shank_thickness(probe_name)
        length = self._get_shank_length(probe_name)

        if is_dual and thickness is None:
            logger.warning(f"No shank thickness found for dual-sided probe: {probe_name}")
        if length is None:
            logger.debug(f"No shank length found for probe: {probe_name}")

        # Process all probe objects in JSON
        all_contacts = []
        contours = []
        contour_columns = ["x", "y"]  # Default column names
        contact_id_offset = 0  # Track contact ID offset for multiple probe objects

        probes_list = data.get("probes", [])

        for probe_idx, probe_obj in enumerate(probes_list):
            # Determine side for dual-sided probes
            if is_dual and len(probes_list) > 1:
                side = "front" if probe_idx == 0 else "back"
            else:
                side = None

            # Extract contact positions
            contact_positions = probe_obj.get("contact_positions", [])

            # Handle contact_ids - might be list or might not exist
            contact_ids_raw = probe_obj.get("contact_ids", None)
            if isinstance(contact_ids_raw, list):
                # If contact IDs are provided in JSON, add offset for subsequent probes
                if probe_idx > 0:
                    # Convert to int if they are strings, then add offset
                    contact_ids = [int(cid) + contact_id_offset for cid in contact_ids_raw]
                else:
                    # Convert to int if they are strings
                    contact_ids = [int(cid) if isinstance(cid, str) else cid for cid in contact_ids_raw]
            else:
                # Generate contact IDs with offset for dual-sided probes
                contact_ids = list(range(contact_id_offset, contact_id_offset + len(contact_positions)))

            # Get contact shapes and dimensions
            contact_shapes = probe_obj.get("contact_shapes", None)
            if not isinstance(contact_shapes, list):
                contact_shapes = ["circle"] * len(contact_positions)

            shape_params = probe_obj.get("contact_shape_params", {})
            if isinstance(shape_params, dict):
                widths = shape_params.get("width", [11] * len(contact_positions))
                heights = shape_params.get("height", [15] * len(contact_positions))
            else:
                widths = [11] * len(contact_positions)
                heights = [15] * len(contact_positions)

            # Get shank IDs if available
            shank_ids_raw = probe_obj.get("shank_ids", None)
            if isinstance(shank_ids_raw, list):
                shank_ids = shank_ids_raw
            else:
                shank_ids = [""] * len(contact_positions)

            # Process each contact
            for i, pos in enumerate(contact_positions):
                x = pos[0]

                # For dual-sided probes: y is the vertical position, z represents the side (depth)
                # For single-sided probes: y is vertical, z is shank thickness (negative)
                if is_dual and thickness is not None:
                    # For dual-sided probes with known thickness
                    # Keep the original y coordinate (vertical position)
                    y = pos[2] if len(pos) > 2 else 0.0
                    # Use z to indicate the side (front=negative, back=positive)
                    half_thickness = thickness / 2.0
                    z = -half_thickness if side == "front" else half_thickness
                else:
                    # For single-sided probes, y is vertical position, z is shank thickness (negative)
                    y = pos[1] if len(pos) > 1 else 0.0
                    # Use negative shank thickness as z value for single-sided probes
                    z = -thickness if thickness is not None else 0.0

                contact = {
                    "contact_ids": str(contact_ids[i]) if i < len(contact_ids)
                                  else str(i),
                    "x": x,
                    "y": y,
                    "z": z,
                    "contact_shapes": contact_shapes[i] if i < len(contact_shapes)
                                     else "circle",
                    "width": widths[i] if i < len(widths) else 11,
                    "height": heights[i] if i < len(heights) else 15,
                    "shank_ids": str(shank_ids[i]) if i < len(shank_ids) else "",
                    "side": side if side else ""
                }
                all_contacts.append(contact)

            # Update contact ID offset for next probe object (for dual-sided probes)
            contact_id_offset += len(contact_positions)

            # Get contour from first probe object only
            if probe_idx == 0 and "probe_planar_contour" in probe_obj:
                contour_data = probe_obj["probe_planar_contour"]
                # Handle both 2D and 3D contours
                if contour_data and len(contour_data) > 0:
                    if len(contour_data[0]) == 2:
                        contours = contour_data
                        contour_columns = ["x", "y"]
                    elif len(contour_data[0]) == 3:
                        # For 3D contours, take x and z coordinates
                        # (y is the depth/side coordinate which stays constant for planar contours)
                        contours = [[p[0], p[2]] for p in contour_data]
                        contour_columns = ["x", "y"]  # Column names in output (extracting x and z from 3D)
                    else:
                        contours = contour_data

        metadata = {
            "name": probe_name,
            "is_dual_sided": is_dual,
            "shank_thickness": thickness,
            "shank_length_mm": length,
            "num_probes": len(probes_list),
            "total_contacts": len(all_contacts),
            "contour_columns": contour_columns  # Store column names for contours
        }

        return all_contacts, contours, metadata

    def process_all_probes(self) -> Tuple[Dict, Dict, List]:
        """Process all probe JSON files in library."""
        json_files = sorted(self.library_path.rglob("*.json"))
        logger.info(f"Found {len(json_files)} JSON files to process")

        all_contacts = {}
        all_contours = {}
        metadata_list = []

        for json_file in json_files:
            try:
                probe_name = json_file.stem
                logger.info(f"Processing: {probe_name}")

                contacts, contours, metadata = self._parse_json_probe(json_file)

                # Convert to DataFrames
                contacts_df = pd.DataFrame(contacts)
                contacts_df.set_index("contact_ids", inplace=True)

                # Use appropriate column names based on what was extracted
                if contours:
                    contours_df = pd.DataFrame(contours, columns=metadata["contour_columns"])
                    # Add shank_length_mm as a column
                    if metadata["shank_length_mm"] is not None:
                        contours_df["shank_length_mm"] = metadata["shank_length_mm"]
                    else:
                        contours_df["shank_length_mm"] = None
                else:
                    contours_df = pd.DataFrame(contours, columns=[])

                all_contacts[probe_name] = contacts_df
                all_contours[probe_name] = contours_df
                metadata_list.append(metadata)

                if metadata["is_dual_sided"]:
                    logger.info(
                        f"  ✓ Dual-sided probe: {metadata['total_contacts']} contacts, "
                        f"thickness: {metadata['shank_thickness']} µm"
                    )

            except Exception as e:
                logger.error(f"Failed to process {json_file.name}: {e}")
                continue

        return all_contacts, all_contours, metadata_list

    def write_excel_files(self, contacts_dict: Dict, contours_dict: Dict):
        """Write data to Excel files."""
        contacts_path = self.output_dir / "probe_contacts.xlsx"
        contours_path = self.output_dir / "probe_contours.xlsx"

        # Write contacts
        logger.info(f"Writing contacts to {contacts_path}")
        with pd.ExcelWriter(contacts_path, engine="openpyxl") as writer:
            for probe_name, df in contacts_dict.items():
                # Limit sheet name to 31 characters
                sheet_name = probe_name[:31]
                df.to_excel(writer, sheet_name=sheet_name)

        # Write contours
        logger.info(f"Writing contours to {contours_path}")
        with pd.ExcelWriter(contours_path, engine="openpyxl") as writer:
            for probe_name, df in contours_dict.items():
                sheet_name = probe_name[:31]
                df.to_excel(writer, sheet_name=sheet_name, index=False)

    def generate_summary(self, metadata_list: List[Dict]):
        """Generate and print summary statistics."""
        total = len(metadata_list)
        dual_sided = [m for m in metadata_list if m["is_dual_sided"]]
        regular = [m for m in metadata_list if not m["is_dual_sided"]]

        print("\n" + "=" * 60)
        print("EXTRACTION SUMMARY")
        print("=" * 60)
        print(f"Total probes processed: {total}")
        print(f"  - Regular probes: {len(regular)}")
        print(f"  - Dual-sided probes: {len(dual_sided)}")

        if dual_sided:
            print("\nDual-sided probes found:")
            for m in dual_sided:
                thickness = m['shank_thickness']
                thickness_str = f"{thickness} µm" if thickness else "MISSING"
                print(f"  - {m['name']}: {m['total_contacts']} contacts, "
                      f"thickness: {thickness_str}")

        print("\nOutput files:")
        print(f"  - {self.output_dir / 'probe_contacts.xlsx'}")
        print(f"  - {self.output_dir / 'probe_contours.xlsx'}")
        print("=" * 60)


def main():
    """Main entry point with command-line argument support."""
    # Get automatic base path based on computer
    base_path = get_base_path()
    computer_name = socket.gethostname()

    # Set default paths based on computer
    if computer_name in ["M-01699", "D-01643"]:
        # Known computers - use full path structure
        default_library = base_path / "probe_maps" / "probe_library"
        default_database = base_path / "ProbesDataBase_2Dshanks_2025.csv"
        default_output = base_path / "probe_maps"
    else:
        # Unknown computer - assume files are in current directory
        default_library = base_path / "probe_library"
        default_database = base_path / "ProbesDataBase_2Dshanks_2025.csv"
        default_output = base_path

    parser = argparse.ArgumentParser(
        description="Extract probe contact and contour data with Z-coordinate calculation"
    )
    parser.add_argument(
        "--library",
        type=Path,
        default=default_library,
        help="Path to probe library folder containing JSON files"
    )
    parser.add_argument(
        "--database",
        type=Path,
        default=default_database,
        help="Path to shank thickness database CSV file"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=default_output,
        help="Output directory for Excel files"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )

    args = parser.parse_args()

    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Use paths from arguments
    library_path = args.library
    database_path = args.database
    output_dir = args.output

    # Validate paths
    if not library_path.exists():
        raise FileNotFoundError(f"Library path not found: {library_path}")
    if not database_path.exists():
        raise FileNotFoundError(f"Database path not found: {database_path}")

    # Create extractor and run
    extractor = ProbeDataExtractor(library_path, database_path, output_dir)

    # Process all probes
    contacts, contours, metadata = extractor.process_all_probes()

    # Write to Excel
    extractor.write_excel_files(contacts, contours)

    # Print summary
    extractor.generate_summary(metadata)


if __name__ == "__main__":
    main()