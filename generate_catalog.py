#!/usr/bin/env python3
"""
Generate an intake catalog for climate model data.
Scans directories and creates a YAML catalog with 6 experiment categories.
"""

import os
import re
import subprocess
from pathlib import Path
from collections import defaultdict
from datetime import datetime
import yaml

# Define the 6 categories and their base directories
CATEGORIES = {
    "TCO95-CORE2-CONTROL": "/work/ab0995/ICCP_AWI_hackthon_2025/TCO95L91-CORE2-ctl1950d",
    "TCO95-CORE2-SSP585": "/work/ab0995/ICCP_AWI_hackthon_2025/TCO95L91-CORE2-ssp585d",
    "TCO319-DART-CONTROL": "/work/ab0995/ICCP_AWI_hackthon_2025/TCo319-DART-ctl1950d-gibbs-charn",
    "TCO319-DART-SSP585": "/work/ab0995/ICCP_AWI_hackthon_2025/TCo319-DART-ssp585d-gibbs-charn",
    "TCO1279-DART-CONTROL": "/work/ab0995/ICCP_AWI_hackthon_2025/TCo1279-DART-1950C",
    "TCO1279-DART-SSP585": "/work/ab0995/ICCP_AWI_hackthon_2025/TCo1279-DART-2080C",
}

def extract_oifs_variable(filename):
    """Extract variable name from oifs filename patterns:
    - atm_remapped_*_YYYY-YYYY.nc
    - atm_remapped_*_YYYYMM-YYYYMM.nc
    - atm_reduced_*_YYYY-YYYY.nc
    - atm_reduced_*_YYYYMM-YYYYMM.nc
    """
    # Pattern: atm_remapped_*_VAR_YYYY-YYYY.nc or atm_remapped_*_VAR_YYYYMM-YYYYMM.nc
    match = re.match(r'atm_(?:remapped|reduced)_[^_]+_(.+?)_\d{4,6}-\d{4,6}\.nc', filename)
    if match:
        return match.group(1)
    return None

def extract_fesom_variable(filename):
    """Extract variable name from fesom filename patterns:
    - var.fesom.YYYY.nc
    - var.fesom.YYYY_MM.nc
    """
    # Pattern: var.fesom.YYYY.nc or var.fesom.YYYY_MM.nc
    match = re.match(r'(.+?)\.fesom\.\d{4}(?:_\d{2})?\.nc', filename)
    if match:
        return match.group(1)
    return None

def detect_frequency(filepath):
    """Detect frequency of a netcdf file using cdo sinfo.
    Returns 'day', 'mon', or None if detection fails.
    
    Uses cdo sinfo to check number of time steps:
    - 365 steps (or close) = daily
    - 12 steps (or close) = monthly
    """
    try:
        result = subprocess.run(
            ['cdo', 'sinfo', str(filepath)],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode != 0:
            return None
        
        # Parse output to find time steps
        # Look for pattern like "time : 365 steps" or "time : 12 steps"
        output = result.stdout
        import re
        # Try multiple patterns to match different cdo sinfo output formats
        match = re.search(r'time\s*:\s*(\d+)\s*steps?', output, re.IGNORECASE | re.MULTILINE)
        if not match:
            # Try alternative pattern with more flexible whitespace
            match = re.search(r'time\s+:\s+(\d+)\s+steps?', output, re.IGNORECASE | re.MULTILINE)
        
        if match:
            num_steps = int(match.group(1))
            
            # Daily: typically 365 steps (or 366 for leap years, or close to 365)
            if num_steps >= 360 and num_steps <= 366:
                return 'day'
            # Monthly: typically 12 steps (or close)
            elif num_steps >= 10 and num_steps <= 13:
                return 'mon'
            # Other frequencies - could add more logic here
            else:
                # Default to day if unclear
                return 'day'
        
        return None
    except Exception:
        return None

def scan_directory(base_dir, subdir, extract_func, detect_freq=False):
    """Scan a directory and group files by variable and optionally frequency.
    
    Args:
        base_dir: Base directory path
        subdir: Subdirectory name (oifs/fesom)
        extract_func: Function to extract variable name from filename
        detect_freq: If True, detect frequency for each variable
    """
    dir_path = Path(base_dir) / "outdata" / subdir
    if not dir_path.exists():
        return {}
    
    if detect_freq:
        # Group by variable first, then detect frequency from first file
        variables_by_name = defaultdict(list)
        
        for nc_file in dir_path.glob("*.nc"):
            var_name = extract_func(nc_file.name)
            if var_name:
                variables_by_name[var_name].append(str(nc_file))
        
        # Detect frequency for each variable (using first file)
        # Then group files by variable and frequency
        variables = defaultdict(lambda: defaultdict(list))
        
        for var_name, file_list in variables_by_name.items():
            # Sort files and use first one to detect frequency
            file_list.sort()
            if file_list:
                freq = detect_frequency(file_list[0])
                if not freq:
                    # If frequency detection fails, use 'day' as default
                    freq = 'day'
                
                # All files for this variable get the same frequency
                variables[var_name][freq] = file_list
        
        # Convert to regular dict
        result = {}
        for var in variables:
            result[var] = {}
            for freq in variables[var]:
                result[var][freq] = variables[var][freq]
        
        return result
    else:
        # Original behavior: group by variable only
        variables = defaultdict(list)
        
        for nc_file in dir_path.glob("*.nc"):
            var_name = extract_func(nc_file.name)
            if var_name:
                variables[var_name].append(str(nc_file))
        
        # Sort file lists
        for var in variables:
            variables[var].sort()
        
        return variables

def generate_catalog():
    """Generate the intake catalog YAML."""
    catalog = {
        "metadata": {
            "version": "1.0",
            "description": "Intake catalog for OIFS and FESOM coupled climate model runs"
        },
        "sources": {}
    }
    
    for category_name, base_dir in CATEGORIES.items():
        print(f"Scanning {category_name}...")
        
        # Scan oifs (atm) directory
        oifs_vars = scan_directory(base_dir, "oifs", extract_oifs_variable, detect_freq=False)
        
        # Scan fesom (ocean) directory with frequency detection
        fesom_vars = scan_directory(base_dir, "fesom", extract_fesom_variable, detect_freq=True)
        
        # Create atm source
        if oifs_vars:
            atm_source_name = f"{category_name}-atm"
            catalog["sources"][atm_source_name] = {
                "driver": "netcdf",
                "description": f"Atmospheric (OIFS) data for {category_name}",
                "metadata": {
                    "category": category_name,
                    "component": "atm",
                    "model": "oifs"
                },
                "args": {
                    "urlpath": list(oifs_vars.values())[0][0] if oifs_vars else "",
                    "chunks": {}
                }
            }
            
            # Add variables as separate entries or as metadata
            for var_name, file_list in oifs_vars.items():
                var_source_name = f"{atm_source_name}-{var_name}"
                catalog["sources"][var_source_name] = {
                    "driver": "netcdf",
                    "description": f"Variable {var_name} from OIFS for {category_name}",
                    "metadata": {
                        "category": category_name,
                        "component": "atm",
                        "model": "oifs",
                        "variable": var_name
                    },
                    "args": {
                        "urlpath": file_list,
                        "chunks": {}
                    }
                }
        
        # Create ocean source with frequency separation
        if fesom_vars:
            ocean_source_name = f"{category_name}-ocean"
            catalog["sources"][ocean_source_name] = {
                "driver": "netcdf",
                "description": f"Ocean (FESOM) data for {category_name}",
                "metadata": {
                    "category": category_name,
                    "component": "ocean",
                    "model": "fesom"
                },
                "args": {
                    "urlpath": "",
                    "chunks": {}
                }
            }
            
            # Add variables grouped by frequency
            for var_name, freq_dict in fesom_vars.items():
                for freq, file_list in freq_dict.items():
                    var_source_name = f"{ocean_source_name}-{var_name}_{freq}"
                    catalog["sources"][var_source_name] = {
                        "driver": "netcdf",
                        "description": f"Variable {var_name} ({freq}) from FESOM for {category_name}",
                        "metadata": {
                            "category": category_name,
                            "component": "ocean",
                            "model": "fesom",
                            "variable": var_name,
                            "frequency": freq
                        },
                        "args": {
                            "urlpath": file_list,
                            "chunks": {}
                        }
                    }
    
    return catalog

def main():
    catalog = generate_catalog()
    
    # Write YAML file
    output_file = Path(__file__).parent / "catalog.yaml"
    with open(output_file, 'w') as f:
        yaml.dump(catalog, f, default_flow_style=False, sort_keys=False, allow_unicode=True)
    
    print(f"\nCatalog generated: {output_file}")
    print(f"Total sources: {len(catalog['sources'])}")

if __name__ == "__main__":
    main()

