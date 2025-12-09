#!/usr/bin/env python3
"""
Test script to verify the intake catalog works correctly.
Run with: module load python3/unstable && python3 test_catalog.py
"""

import intake
import os

def test_catalog():
    """Test the intake catalog."""
    print("=" * 60)
    print("Testing Intake Catalog")
    print("=" * 60)
    
    # Open catalog
    print("\n1. Opening catalog...")
    try:
        cat = intake.open_catalog('catalog.yaml')
        print(f"   ✓ Catalog opened successfully")
        print(f"   Total sources: {len(cat)}")
    except Exception as e:
        print(f"   ✗ Error opening catalog: {e}")
        return False
    
    # Check categories
    print("\n2. Checking categories...")
    categories = set()
    for name, source in cat.items():
        if hasattr(source, 'metadata') and 'category' in source.metadata:
            categories.add(source.metadata['category'])
    
    expected_categories = {
        'TCO95-CORE2-CONTROL', 'TCO95-CORE2-SSP585',
        'TCO319-DART-CONTROL', 'TCO319-DART-SSP585',
        'TCO1279-DART-CONTROL', 'TCO1279-DART-SSP585'
    }
    
    if categories == expected_categories:
        print(f"   ✓ All 6 categories found:")
        for cat_name in sorted(categories):
            print(f"     - {cat_name}")
    else:
        print(f"   ✗ Category mismatch!")
        print(f"     Expected: {expected_categories}")
        print(f"     Found: {categories}")
        return False
    
    # Test source access
    print("\n3. Testing source access...")
    test_sources = [
        'TCO95-CORE2-CONTROL-atm-2t_6h',
        'TCO95-CORE2-CONTROL-ocean-temp1-31',
        'TCO1279-DART-CONTROL-atm-2t_3h',
        'TCO1279-DART-CONTROL-ocean-fh',
    ]
    
    for source_name in test_sources:
        try:
            source = cat[source_name]
            if isinstance(source.urlpath, list):
                file_count = len(source.urlpath)
                first_file = source.urlpath[0]
                exists = os.path.exists(first_file)
                print(f"   ✓ {source_name}: {file_count} files, first exists: {exists}")
            else:
                print(f"   ✓ {source_name}: Single file")
        except Exception as e:
            print(f"   ✗ {source_name}: Error - {e}")
            return False
    
    # Test filtering
    print("\n4. Testing category filtering...")
    category = 'TCO95-CORE2-CONTROL'
    atm_sources = {k: v for k, v in cat.items() 
                   if hasattr(v, 'metadata') and 
                   v.metadata.get('component') == 'atm' and 
                   v.metadata.get('category') == category}
    ocean_sources = {k: v for k, v in cat.items() 
                     if hasattr(v, 'metadata') and 
                     v.metadata.get('component') == 'ocean' and 
                     v.metadata.get('category') == category}
    
    print(f"   ✓ {category}:")
    print(f"     - Atmospheric variables: {len(atm_sources)}")
    print(f"     - Ocean variables: {len(ocean_sources)}")
    
    # Summary
    print("\n" + "=" * 60)
    print("Summary Statistics")
    print("=" * 60)
    
    stats = {}
    for name, source in cat.items():
        if hasattr(source, 'metadata') and 'category' in source.metadata:
            cat_name = source.metadata['category']
            component = source.metadata.get('component', 'unknown')
            if cat_name not in stats:
                stats[cat_name] = {'atm': 0, 'ocean': 0}
            if component in stats[cat_name]:
                stats[cat_name][component] += 1
    
    for cat_name in sorted(stats.keys()):
        print(f"\n{cat_name}:")
        print(f"  Atmospheric variables: {stats[cat_name]['atm']}")
        print(f"  Ocean variables: {stats[cat_name]['ocean']}")
    
    print("\n" + "=" * 60)
    print("✓ All tests passed!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    success = test_catalog()
    exit(0 if success else 1)

