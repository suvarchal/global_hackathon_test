#!/usr/bin/env python3
"""
Example usage of hierarchical catalog access.
Usage: category → frequency → variable → to_dask()
"""

from hierarchical_catalog import open_hierarchical

# Open the hierarchical catalog
cat = open_hierarchical('catalog.yaml')

# Example 1: Access TCO95-CORE2-CONTROL, 6h frequency, 2t variable
print("Example 1: Accessing 2m temperature at 6h frequency")
print("=" * 60)

category = 'TCO95-CORE2-CONTROL'
frequency = '6h'
variable = '2t'

# Hierarchical access
ds = cat[category].atm[frequency][variable].to_dask()

print(f"Dataset shape: {ds.dims}")
print(f"Variables: {list(ds.data_vars)}")
print(f"Coordinates: {list(ds.coords)}")

# Example 2: Access day frequency variable
print("\nExample 2: Accessing precipitation at day frequency")
print("=" * 60)

ds2 = cat[category]['atm']['day']['cp'].to_dask()
print(f"Dataset shape: {ds2.dims}")
print(f"Variables: {list(ds2.data_vars)}")

# Example 3: List available variables for a frequency
print("\nExample 3: Listing all variables at 6h frequency")
print("=" * 60)
for var in cat[category]['atm']['6h'].list_variables():
    print(f"  - {var}")

# Example 4: Access ocean data with frequency separation
print("\nExample 4: Accessing ocean temperature")
print("=" * 60)
# List ocean frequencies
ocean_freqs = cat[category]['ocean'].list_frequencies()
print(f"Available ocean frequencies: {ocean_freqs}")

# List variables at day frequency
ocean_vars_day = cat[category]['ocean']['day'].list_variables()
print(f"Available ocean variables at 'day': {ocean_vars_day[:5]}...")

# Access ocean variable with frequency
ocean_temp = cat[category]['ocean']['day']['temp1-31'].to_dask()
print(f"Ocean temp dataset shape: {ocean_temp.dims}")

