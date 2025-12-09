# Quick Start: Hierarchical Catalog Access

This guide walks you through accessing climate model data using the hierarchical catalog API.

## 1. Open the Catalog

```python
from hierarchical_catalog import open_hierarchical

cat = open_hierarchical('catalog.yaml')
```

## 2. List Available Categories

Start by exploring what categories (experiments) are available:

```python
categories = cat.list_categories()
print(categories)
# Returns: ['TCO1279-DART-CONTROL', 'TCO1279-DART-SSP585', 'TCO319-DART-CONTROL', 
#           'TCO319-DART-SSP585', 'TCO95-CORE2-CONTROL', 'TCO95-CORE2-SSP585']
```

## 3. Select a Category and Explore Realms

Each category has two realms: `'atm'` (atmospheric/OIFS) and `'ocean'` (FESOM).

```python
# Select a category
category = 'TCO95-CORE2-CONTROL'

# Access realms
cat[category]['atm']   # Atmospheric data
cat[category]['ocean'] # Ocean data
```

## 4. List Available Frequencies

Each realm has different time frequencies. Use `list_frequencies()` to see what's available:

```python
# Atmospheric frequencies
atm_freqs = cat[category]['atm'].list_frequencies()
print(atm_freqs)
# Returns: ['6h', 'day']  (6-hourly and daily)

# Ocean frequencies
ocean_freqs = cat[category]['ocean'].list_frequencies()
print(ocean_freqs)
# Returns: ['day', 'mon']  (daily and monthly)
```

**Note:** Atmospheric `'1d'` is normalized to `'day'` for consistency with ocean naming.

## 5. List Variables for a Frequency

Once you've selected a frequency, use `list_variables()` to see available variables:

```python
# Select a frequency
frequency = '6h'  # or 'day', 'mon'

# List variables for atmospheric data
atm_vars = cat[category]['atm'][frequency].list_variables()
print(atm_vars)
# Example: ['10u', '10v', '2t', 'hcc', 'lcc', 'mcc', 'pl_w', 'tcc']

# List variables for ocean data
ocean_freq = 'day'  # or 'mon'
ocean_vars = cat[category]['ocean'][ocean_freq].list_variables()
print(ocean_vars)
# Example: ['a_ice', 'm_ice', 'salt1-31', 'temp1-31', 'u1-31', 'uice', 'v1-31', 'vice', 'w1-31']
```

## 6. Select Variable and Create xarray Dataset

Finally, select a variable and load it as an xarray Dataset using `.to_dask()`:

```python
# Select variable
variable = '2t'  # 2m temperature

# Create xarray Dataset
ds = cat[category]['atm'][frequency][variable].to_dask()
print(ds)
# Returns: <xarray.Dataset>
# Dimensions: (lat: 192, lon: 400, time_counter: 29220, ...)
# ...
```

## Complete Example: Step-by-Step

Here's a complete example following the full workflow:

```python
from hierarchical_catalog import open_hierarchical

# 1. Open catalog
cat = open_hierarchical('catalog.yaml')

# 2. List categories
categories = cat.list_categories()
print(f"Available categories: {categories}")

# 3. Select a category
category = 'TCO95-CORE2-CONTROL'

# 4. List frequencies for atmospheric realm
atm_freqs = cat[category]['atm'].list_frequencies()
print(f"Atmospheric frequencies: {atm_freqs}")

# 5. Select a frequency
frequency = atm_freqs[0]  # e.g., '6h'

# 6. List variables at this frequency
variables = cat[category]['atm'][frequency].list_variables()
print(f"Variables at '{frequency}': {variables}")

# 7. Select a variable
variable = variables[0]  # e.g., '2t'

# 8. Load data as xarray Dataset
ds = cat[category]['atm'][frequency][variable].to_dask()
print(f"Dataset shape: {ds.dims}")
print(f"Data variables: {list(ds.data_vars)}")
```

## Quick Access Pattern

Once you know what you want, you can access it directly:

```python
# Atmospheric: category → realm → frequency → variable → to_dask()
ds = cat['TCO95-CORE2-CONTROL']['atm']['6h']['2t'].to_dask()

# Ocean: category → realm → frequency → variable → to_dask()
ds = cat['TCO95-CORE2-CONTROL']['ocean']['day']['temp1-31'].to_dask()
ds = cat['TCO95-CORE2-CONTROL']['ocean']['mon']['MLD2'].to_dask()
```

## Frequency Reference

### Atmospheric (OIFS)
- `'6h'` - 6-hourly data
- `'day'` - Daily data (normalized from `'1d'`)

### Ocean (FESOM)
- `'day'` - Daily data (365 time steps per year)
- `'mon'` - Monthly data (12 time steps per year)

## All Available Categories

- `TCO95-CORE2-CONTROL` - TCO95-CORE2 1950 constant GHG control
- `TCO95-CORE2-SSP585` - TCO95-CORE2 transient GHG SSP585
- `TCO319-DART-CONTROL` - TCO319-DART 1950 constant GHG control
- `TCO319-DART-SSP585` - TCO319-DART transient GHG SSP585
- `TCO1279-DART-CONTROL` - TCO1279-DART 1950 constant GHG control
- `TCO1279-DART-SSP585` - TCO1279-DART 2080-2092 transient GHG SSP585

## Run Examples

```bash
module load python3/unstable
python3 quick_start.py
```
