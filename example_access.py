#!/usr/bin/env python3
"""
Simplest way to access TCO95-CORE2-CONTROL data from the catalog.
"""

import intake

# Open the catalog
cat = intake.open_catalog('catalog.yaml')

# Method 1: Get all sources for TCO95-CORE2-CONTROL
category = 'TCO95-CORE2-CONTROL'
category_sources = {k: v for k, v in cat.items() if category in k}

print(f"All sources for {category}:")
print(f"Total: {len(category_sources)} sources\n")

# Method 2: Filter by component
atm_sources = {k: v for k, v in cat.items() 
               if v.metadata.get('category') == category 
               and v.metadata.get('component') == 'atm'}

ocean_sources = {k: v for k, v in cat.items() 
                 if v.metadata.get('category') == category 
                 and v.metadata.get('component') == 'ocean'}

print(f"Atmospheric (OIFS) variables: {len(atm_sources)}")
for name in sorted(atm_sources.keys()):
    print(f"  - {name}")

print(f"\nOcean (FESOM) variables: {len(ocean_sources)}")
for name in sorted(ocean_sources.keys()):
    print(f"  - {name}")

# Method 3: Access a specific variable directly
print("\n" + "="*60)
print("Example: Accessing a specific variable")
print("="*60)

# Access atmospheric temperature data
atm_temp = cat['TCO95-CORE2-CONTROL-atm-2t_6h']
print(f"\nSource: TCO95-CORE2-CONTROL-atm-2t_6h")
print(f"Files: {len(atm_temp.urlpath)}")
print(f"First file: {atm_temp.urlpath[0]}")

# To actually load the data (requires intake-xarray and xarray):
# ds = atm_temp.to_dask()  # or .to_xarray()

# Access ocean temperature data
ocean_temp = cat['TCO95-CORE2-CONTROL-ocean-temp1-31']
print(f"\nSource: TCO95-CORE2-CONTROL-ocean-temp1-31")
print(f"Files: {len(ocean_temp.urlpath)}")
print(f"First file: {ocean_temp.urlpath[0]}")

