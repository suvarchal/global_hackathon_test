#!/usr/bin/env python3
"""
Hierarchical catalog wrapper for accessing data by category → frequency → variable.
Provides a convenient interface: cat[category][frequency][variable].to_dask()
"""

import intake
import re
from collections import defaultdict


class FrequencyView:
    """View of variables for a specific frequency."""
    
    def __init__(self, catalog, category, component, frequency):
        self.catalog = catalog
        self.category = category
        self.component = component
        self.frequency = frequency
        
    def __getitem__(self, variable):
        """Get a specific variable source."""
        # Handle frequency mapping: 'day' can match both 'day' and '1d' patterns for atm
        if self.frequency == 'day' and self.component == 'atm':
            freq_patterns = ['day', '1d']
        else:
            freq_patterns = [self.frequency]
        
        # Try each frequency pattern
        for freq_pattern in freq_patterns:
            source_name = f"{self.category}-{self.component}-{variable}_{freq_pattern}"
            
            # Try exact match first
            if source_name in self.catalog:
                return self.catalog[source_name]
            
            # Try with frequency variations (e.g., 6h_pl, 1d)
            for key in self.catalog:
                if (key.startswith(f"{self.category}-{self.component}-{variable}_") and 
                    freq_pattern in key):
                    return self.catalog[key]
        
        raise KeyError(f"Variable '{variable}' with frequency '{self.frequency}' not found")
    
    def __iter__(self):
        """Iterate over available variables for this frequency."""
        prefix = f"{self.category}-{self.component}-"
        
        # Handle frequency mapping: 'day' can match both 'day' and '1d' patterns
        if self.frequency == 'day' and self.component == 'atm':
            freq_patterns = ['_day', '_1d']
        else:
            freq_patterns = [f"_{self.frequency}"]
        
        seen_vars = set()
        for key in self.catalog:
            if key.startswith(prefix):
                var_part = key[len(prefix):]
                for freq_pattern in freq_patterns:
                    if freq_pattern in var_part:
                        # Extract variable name
                        var_name = var_part.split(freq_pattern)[0]
                        if var_name not in seen_vars:
                            seen_vars.add(var_name)
                            yield var_name
                        break
    
    def __repr__(self):
        vars_list = list(self)
        return f"FrequencyView(category='{self.category}', component='{self.component}', frequency='{self.frequency}', variables={len(vars_list)})"
    
    def list_variables(self):
        """List all available variables for this frequency."""
        return sorted(list(self))


class ComponentView:
    """View of frequencies for a specific component (atm/ocean)."""
    
    def __init__(self, catalog, category, component):
        self.catalog = catalog
        self.category = category
        self.component = component
        self._frequencies = None
    
    def _get_frequencies(self):
        """Extract available frequencies from variable names."""
        if self._frequencies is not None:
            return self._frequencies
        
        prefix = f"{self.category}-{self.component}-"
        frequencies = set()
        
        for key in self.catalog:
            if key.startswith(prefix) and key != prefix.rstrip('-'):
                # Extract variable part
                var_part = key[len(prefix):]
                
                # For OIFS (atm), extract frequency from patterns like "2t_6h", "cp_1d"
                if self.component == 'atm':
                    # Match patterns: var_6h, var_1d, var_6h_pl, var_1m, var_3h
                    match = re.search(r'_([1-9]\d*[hdm])(?:_\w+)?$', var_part)
                    if match:
                        freq = match.group(1)
                        # Normalize '1d' to 'day' to match ocean frequency naming
                        if freq == '1d':
                            freq = 'day'
                        frequencies.add(freq)
                # For FESOM (ocean), extract frequency from patterns like "var_day", "var_mon"
                elif self.component == 'ocean':
                    # Match patterns: var_day, var_mon
                    match = re.search(r'_([a-z]+)$', var_part)
                    if match:
                        freq = match.group(1)
                        if freq in ['day', 'mon']:
                            frequencies.add(freq)
        
        self._frequencies = sorted(frequencies)
        return self._frequencies
    
    def __getitem__(self, key):
        """Get a view for a specific frequency (works for both atm and ocean)."""
        # First check if key is a frequency
        frequencies = self._get_frequencies()
        if key in frequencies:
            return FrequencyView(self.catalog, self.category, self.component, key)
        
        # If not a frequency and ocean component, try direct variable access (backward compatibility)
        if self.component == 'ocean':
            prefix = f"{self.category}-{self.component}-"
            # Try to find variable with any frequency
            for catalog_key in self.catalog:
                if catalog_key.startswith(prefix):
                    var_part = catalog_key[len(prefix):]
                    # Extract base variable name (remove frequency suffix)
                    base_var = re.sub(r'_(day|mon)$', '', var_part)
                    if base_var == key:
                        # Return first match (prefer day over mon)
                        return self.catalog[catalog_key]
            available = self.get_variables()[:10]
            raise KeyError(f"Ocean variable '{key}' not found. Available frequencies: {frequencies}, variables: {available}...")
        
        # For atm component, key must be a frequency
        raise KeyError(f"Frequency '{key}' not found. Available: {frequencies}")
    
    def __repr__(self):
        freqs = self._get_frequencies()
        if self.component == 'ocean':
            return f"ComponentView(category='{self.category}', component='{self.component}', note='Ocean variables do not use frequency separation')"
        return f"ComponentView(category='{self.category}', component='{self.component}', frequencies={freqs})"
    
    def list_frequencies(self):
        """List all available frequencies."""
        return self._get_frequencies()
    
    def get_variables(self, frequency=None):
        """Get variables, optionally filtered by frequency."""
        if frequency:
            return self[frequency].list_variables()
        
        # Return all variables (for ocean or when frequency not specified)
        prefix = f"{self.category}-{self.component}-"
        variables = set()
        
        for key in self.catalog:
            if key.startswith(prefix) and key != prefix.rstrip('-'):
                var_part = key[len(prefix):]
                # For ocean, extract base variable name (remove frequency suffix)
                if self.component == 'ocean':
                    base_var = re.sub(r'_(day|mon)$', '', var_part)
                    variables.add(base_var)
                # For atm, extract base variable name
                else:
                    # Remove frequency suffix (handle both '1d' and 'day' patterns)
                    match = re.match(r'(.+?)_\d+[hdm]', var_part)
                    if match:
                        variables.add(match.group(1))
                    else:
                        variables.add(var_part)
        
        return sorted(list(variables))
    
    def __getattr__(self, name):
        """Allow direct access to ocean variables by name (for ocean component)."""
        # Don't intercept private attributes
        if name.startswith('_'):
            raise AttributeError(f"'{self.__class__.__name__}' object has no attribute '{name}'")
        
        # Check if it's a standard method/attribute that shouldn't be treated as a variable
        common_methods = ['to_dask', 'to_xarray', 'read', 'discover', 'list_variables']
        if name in common_methods:
            raise AttributeError(f"'{self.__class__.__name__}' object has no attribute '{name}'. "
                               f"For ocean data, use get_variables() to list variables, "
                               f"then access them with ['variable_name']")
        
        if self.component == 'ocean':
            # Try to find a variable with this name
            prefix = f"{self.category}-{self.component}-"
            for key in self.catalog:
                if key.startswith(prefix) and key.endswith(f"-{name}"):
                    return self.catalog[key]
                elif key == f"{prefix}{name}":
                    return self.catalog[key]
            raise AttributeError(f"Variable '{name}' not found in ocean data. "
                               f"Available variables: {self.get_variables()[:5]}...")
        raise AttributeError(f"'{self.__class__.__name__}' object has no attribute '{name}'")


class CategoryView:
    """View of components for a specific category."""
    
    def __init__(self, catalog, category):
        self.catalog = catalog
        self.category = category
    
    def __getitem__(self, component):
        """Get a view for a specific component (atm/ocean)."""
        if component not in ['atm', 'ocean']:
            raise KeyError(f"Component must be 'atm' or 'ocean', got '{component}'")
        return ComponentView(self.catalog, self.category, component)
    
    def __repr__(self):
        return f"CategoryView(category='{self.category}', components=['atm', 'ocean'])"
    
    # Keep properties for backward compatibility, but dictionary access is primary
    @property
    def atm(self):
        """Convenience property for atmospheric data."""
        return self['atm']
    
    @property
    def ocean(self):
        """Convenience property for ocean data."""
        return self['ocean']


class HierarchicalCatalog:
    """Hierarchical wrapper around intake catalog."""
    
    def __init__(self, catalog_path='catalog.yaml'):
        """Initialize with catalog path."""
        self.base_catalog = intake.open_catalog(catalog_path)
        self._categories = None
    
    def _get_categories(self):
        """Extract available categories."""
        if self._categories is not None:
            return self._categories
        
        categories = set()
        for key, source in self.base_catalog.items():
            if hasattr(source, 'metadata') and 'category' in source.metadata:
                categories.add(source.metadata['category'])
        
        self._categories = sorted(categories)
        return self._categories
    
    def __getitem__(self, category):
        """Get a view for a specific category."""
        if category not in self._get_categories():
            raise KeyError(f"Category '{category}' not found. Available: {self._get_categories()}")
        return CategoryView(self.base_catalog, category)
    
    def __repr__(self):
        return f"HierarchicalCatalog(categories={len(self._get_categories())})"
    
    def list_categories(self):
        """List all available categories."""
        return self._get_categories()


# Convenience function
def open_hierarchical(catalog_path='catalog.yaml'):
    """Open a hierarchical catalog."""
    return HierarchicalCatalog(catalog_path)


if __name__ == "__main__":
    # Example usage
    cat = open_hierarchical('catalog.yaml')
    
    print("Available categories:", cat.list_categories())
    print("\n" + "="*60)
    
    # Access by category → component → frequency → variable
    category = 'TCO95-CORE2-CONTROL'
    print(f"\nAccessing {category}:")
    print(f"  Available frequencies (atm): {cat[category]['atm'].list_frequencies()}")
    
    # Access a specific variable
    print(f"\nExample: Accessing 2t variable at 6h frequency")
    print(f"  cat['{category}']['atm']['6h']['2t'].to_dask()")
    
    # List variables for a frequency
    print(f"\nVariables at 6h frequency:")
    for var in cat[category]['atm']['6h'].list_variables():
        print(f"  - {var}")
    
    print(f"\nVariables at day frequency:")
    for var in cat[category]['atm']['day'].list_variables():
        print(f"  - {var}")

