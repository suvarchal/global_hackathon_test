#!/usr/bin/env python3
"""
Quick start guide for hierarchical catalog access.
Follows the workflow: list categories → select realm → list frequencies → list variables → to_dask()
"""

from hierarchical_catalog import open_hierarchical

# ============================================================================
# COMPLETE WORKFLOW EXAMPLE
# ============================================================================

print("=" * 60)
print("Hierarchical Catalog Access - Complete Workflow")
print("=" * 60)

# 1. Open the catalog
cat = open_hierarchical('catalog.yaml')

# 2. List available categories
print("\n1. List categories:")
categories = cat.list_categories()
print(f"   Available categories: {categories}")

# 3. Select a category
category = 'TCO95-CORE2-CONTROL'
print(f"\n2. Selected category: {category}")
print(f"   Available realms: ['atm', 'ocean']")

# 4. List frequencies for atmospheric realm
print("\n3. List frequencies:")
atm_freqs = cat[category]['atm'].list_frequencies()
ocean_freqs = cat[category]['ocean'].list_frequencies()
print(f"   Atmospheric frequencies: {atm_freqs}")
print(f"   Ocean frequencies: {ocean_freqs}")

# 5. Select a frequency
frequency = atm_freqs[0] if atm_freqs else None
print(f"\n4. Selected frequency: {frequency}")

# 6. List variables at this frequency
if frequency:
    variables = cat[category]['atm'][frequency].list_variables()
    print(f"\n5. Variables at '{frequency}': {variables[:5]}...")

# 7. Select a variable
variable = variables[0] if frequency and variables else None
print(f"\n6. Selected variable: {variable}")

# 8. Load data as xarray Dataset
if frequency and variable:
    print(f"\n7. Loading data with to_dask():")
    ds = cat[category]['atm'][frequency][variable].to_dask()
    print(f"   ✓ Success!")
    print(f"   Dimensions: {ds.dims}")
    print(f"   Data variables: {list(ds.data_vars)}")

# ============================================================================
# ADDITIONAL EXAMPLES
# ============================================================================

print("\n" + "=" * 60)
print("Additional Examples")
print("=" * 60)

# Example: Ocean data
print("\nExample: Ocean daily temperature")
ocean_freq = ocean_freqs[0] if ocean_freqs else None
if ocean_freq:
    ocean_vars = cat[category]['ocean'][ocean_freq].list_variables()
    if 'temp1-31' in ocean_vars:
        ds_ocean = cat[category]['ocean'][ocean_freq]['temp1-31'].to_dask()
        print(f"   ✓ Ocean temp dataset shape: {ds_ocean.dims}")

# Example: Ocean monthly data
if 'mon' in ocean_freqs:
    ocean_vars_mon = cat[category]['ocean']['mon'].list_variables()
    print(f"\nExample: Ocean monthly variables: {ocean_vars_mon[:3]}...")
    if ocean_vars_mon:
        ds_mon = cat[category]['ocean']['mon'][ocean_vars_mon[0]].to_dask()
        print(f"   ✓ Monthly dataset shape: {ds_mon.dims}")

print("\n" + "=" * 60)
print("✓ Complete workflow demonstrated!")
print("=" * 60)
