# Intake Catalog for OIFS-FESOM Climate Model Data

This catalog provides access to climate model data from coupled OIFS (atmospheric) and FESOM (ocean) model runs.

## Categories

The catalog contains 6 experiment categories:

1. **TCO95-CORE2-CONTROL** - TCO95-CORE2 1950 constant GHG control
2. **TCO95-CORE2-SSP585** - TCO95-CORE2 transient GHG SSP585
3. **TCO319-DART-CONTROL** - TCO319-DART 1950 constant GHG control (without Gibbs ringing in the arctic and charnock tuning)
4. **TCO319-DART-SSP585** - TCO319-DART transient GHG SSP585 (without Gibbs ringing in the arctic and charnock tuning)
5. **TCO1279-DART-CONTROL** - TCO1279-DART 1950 constant GHG control (with charnock tuning)
6. **TCO1279-DART-SSP585** - TCO1279-DART 2080-2092 transient GHG SSP585 (with charnock tuning)

## Data Structure

Each category contains:
- **atm** (atmospheric) data from OIFS model
- **ocean** data from FESOM model

Within each component, variables are organized as separate data sources.

## Usage

### Hierarchical Access (Recommended)

The simplest way to access data is using the hierarchical catalog wrapper:

```python
from hierarchical_catalog import open_hierarchical

# Open the hierarchical catalog
cat = open_hierarchical('catalog.yaml')

# Access by category → component → frequency → variable → to_dask()
# For OIFS (atmospheric) data:
ds = cat['TCO95-CORE2-CONTROL']['atm']['6h']['2t'].to_dask()

# For daily frequency (unified naming):
ds = cat['TCO95-CORE2-CONTROL']['atm']['day']['cp'].to_dask()

# List available frequencies:
frequencies = cat['TCO95-CORE2-CONTROL']['atm'].list_frequencies()
# Returns: ['6h', 'day']  (note: '1d' is normalized to 'day' for consistency with ocean)

# List variables for a frequency:
vars_6h = cat['TCO95-CORE2-CONTROL']['atm']['6h'].list_variables()
# Returns: ['10u', '10v', '2t', 'hcc', 'lcc', 'mcc', 'pl_w', 'tcc']

# For ocean data (with frequency separation - same pattern as atm):
ds_ocean = cat['TCO95-CORE2-CONTROL']['ocean']['day']['temp1-31'].to_dask()

# List available frequencies:
ocean_freqs = cat['TCO95-CORE2-CONTROL']['ocean'].list_frequencies()
# Returns: ['day', 'mon'] (or ['day'] if only daily data)

# List available ocean variables for a frequency:
ocean_vars = cat['TCO95-CORE2-CONTROL']['ocean']['day'].list_variables()
# Returns: ['MLD2', 'a_ice', 'fh', 'm_ice', 'salt1-31', 'temp1-31', ...]
```

### Basic Usage (Direct Intake)

```python
import intake

# Open the catalog
cat = intake.open_catalog('catalog.yaml')

# List all available sources
print(list(cat))

# Access a specific category's atmospheric data
atm_data = cat['TCO95-CORE2-CONTROL-atm-2t_6h'].to_dask()

# Access a specific category's ocean data
ocean_data = cat['TCO95-CORE2-CONTROL-ocean-temp1-31'].to_dask()

# Get all variables for a category
control_atm_vars = [name for name in cat if 'TCO95-CORE2-CONTROL-atm' in name]
control_ocean_vars = [name for name in cat if 'TCO95-CORE2-CONTROL-ocean' in name]
```

### Filtering by Category

```python
# Get all sources for a specific category
category = 'TCO95-CORE2-CONTROL'
category_sources = {k: v for k, v in cat.items() if category in k}

# Get only atmospheric variables
atm_sources = {k: v for k, v in cat.items() 
               if v.metadata.get('component') == 'atm' 
               and v.metadata.get('category') == category}

# Get only ocean variables
ocean_sources = {k: v for k, v in cat.items() 
                if v.metadata.get('component') == 'ocean' 
                and v.metadata.get('category') == category}
```

### Accessing Metadata

```python
# Get metadata for a source
source = cat['TCO95-CORE2-CONTROL-atm-2t_6h']
print(source.metadata)
# {'category': 'TCO95-CORE2-CONTROL', 'component': 'atm', 'model': 'oifs', 'variable': '2t_6h'}

# Get description
print(source.description)
```

## Source Naming Convention

Sources are named using the pattern: `{CATEGORY}-{COMPONENT}-{VARIABLE}`

- `{CATEGORY}`: One of the 6 experiment categories
- `{COMPONENT}`: Either `atm` (atmospheric/OIFS) or `ocean` (FESOM)
- `{VARIABLE}`: The variable name extracted from the filename

Examples:
- `TCO95-CORE2-CONTROL-atm-2t_6h` - 2m temperature from OIFS
- `TCO95-CORE2-CONTROL-ocean-temp1-31` - Temperature from FESOM

## Testing the Catalog

To verify the catalog works correctly:

```bash
module load python3/unstable
python3 test_catalog.py
```

This will run a comprehensive test suite checking:
- Catalog loading
- All 6 categories are present
- Source access and file paths
- Category filtering
- File existence

## Regenerating the Catalog

If new data files are added, regenerate the catalog by running:

```bash
module load python3/unstable
python3 generate_catalog.py
```

This will scan all directories and update `catalog.yaml`.

## Data Locations

- TCO95-CORE2-CONTROL: `/work/ab0995/ICCP_AWI_hackthon_2025/TCO95L91-CORE2-ctl1950d`
- TCO95-CORE2-SSP585: `/work/ab0995/ICCP_AWI_hackthon_2025/TCO95L91-CORE2-ssp585d`
- TCO319-DART-CONTROL: `/work/ab0995/ICCP_AWI_hackthon_2025/TCo319-DART-ctl1950d-gibbs-charn`
- TCO319-DART-SSP585: `/work/ab0995/ICCP_AWI_hackthon_2025/TCo319-DART-ssp585d-gibbs-charn`
- TCO1279-DART-CONTROL: `/work/ab0995/ICCP_AWI_hackthon_2025/TCo1279-DART-1950C`
- TCO1279-DART-SSP585: `/work/ab0995/ICCP_AWI_hackthon_2025/TCo1279-DART-2080C`

## Requirements

- `intake` - For catalog access
- `intake-xarray` - For NetCDF data access (if using `.to_dask()`)
- `xarray` - For working with NetCDF data
- `dask` - For lazy loading of large datasets

Install with:
```bash
pip install intake intake-xarray xarray dask
```

