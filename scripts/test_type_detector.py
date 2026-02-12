"""
Script: Test du détecteur de types de données
Usage: python test_type_detector.py
"""

from modules import DataTypeDetector

print("🔍 Test du détecteur de types de données\n")
print("="*80 + "\n")

detector = DataTypeDetector()

test_values = {
    'NULL': ['', '  ', 'NULL', 'null', 'N/A', 'NA'],
    'BOOLEAN': ['TRUE', 'FALSE', 'true', 'false', 'Yes', 'No'],
    'INTEGER': ['42', '0', '-15', '1000000'],
    'FLOAT': ['3.14', '0.5', '-2.7', '1.5e10'],
    'DATE': ['2024-01-15', '15/01/2024'],
    'DATETIME': ['2024-01-15 10:30:00'],
    'TIMESTAMP': ['2024-01-15T10:30:00Z'],
    'STRING': ['Hello', 'Product Name']
}

all_passed = True

for expected_type, values in test_values.items():
    print(f"Test {expected_type}:")
    for value in values:
        detected = detector.detect_value_type(value)
        if detected == expected_type:
            print(f"  ✅ '{value}' → {detected}")
        else:
            print(f"  ❌ '{value}' → {detected} (attendu: {expected_type})")
            all_passed = False
    print()

print("="*80)
if all_passed:
    print("✅ Tous les tests passés!")
else:
    print("❌ Certains tests ont échoué")
print("="*80 + "\n")
