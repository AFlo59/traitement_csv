"""
Script de test pour valider tous les modules
"""

import os
import sys

print("🧪 Test de l'architecture modulaire\n")
print("="*80)

# Test des imports
print("📦 Test des imports des modules...")
try:
    from modules import (
        download_file,
        detect_encoding,
        convert_to_utf8,
        detect_delimiter,
        detect_header,
        clean_csv,
        validate_csv,
        analyze_columns,
        DataTypeDetector,
        generate_bigquery_schema,
        save_schema,
        generate_report
    )
    print("✅ Tous les modules importés avec succès\n")
except Exception as e:
    print(f"❌ Erreur d'import: {e}\n")
    sys.exit(1)

# Test du détecteur de types
print("="*80)
print("🔍 Test du détecteur de types de données\n")

detector = DataTypeDetector()

test_values = {
    'NULL': ['', '  ', 'NULL', 'null', 'N/A', 'NA'],
    'BOOLEAN': ['TRUE', 'FALSE', 'true', 'false', 'Yes', 'No', 'Y', 'N'],
    'INTEGER': ['42', '0', '-15', '1000000'],
    'FLOAT': ['3.14', '0.5', '-2.7', '1.5e10'],
    'DATE': ['2024-01-15', '15/01/2024', '15-01-2024'],
    'DATETIME': ['2024-01-15 10:30:00', '15/01/2024 10:30:00'],
    'TIMESTAMP': ['2024-01-15T10:30:00Z', '2024-01-15 10:30:00.123'],
    'STRING': ['Hello', 'Product Name', 'ABC-123', 'Mixed 123 Text']
}

for expected_type, values in test_values.items():
    print(f"Test {expected_type}:")
    for value in values:
        detected = detector.detect_value_type(value)
        status = "✅" if detected == expected_type else f"❌ (détecté: {detected})"
        print(f"  '{value}' → {status}")
    print()

# Test de la hiérarchie des types
print("="*80)
print("📊 Test de la détection de type dominant\n")

test_scenarios = [
    {
        'name': 'Colonne avec majorité FLOAT',
        'types': ['FLOAT'] * 80 + ['INTEGER'] * 15 + ['NULL'] * 5,
        'expected': 'FLOAT'
    },
    {
        'name': 'Colonne avec majorité INTEGER',
        'types': ['INTEGER'] * 90 + ['NULL'] * 10,
        'expected': 'INTEGER'
    },
    {
        'name': 'Colonne mixte',
        'types': ['STRING'] * 40 + ['INTEGER'] * 30 + ['FLOAT'] * 30,
        'expected': 'STRING'  # Type le plus élevé avec > 10%
    },
    {
        'name': 'Colonne avec NULLs',
        'types': ['NULL'] * 50 + ['INTEGER'] * 50,
        'expected': 'INTEGER'
    }
]

for scenario in test_scenarios:
    dominant, counts = detector.get_dominant_type(scenario['types'])
    status = "✅" if dominant == scenario['expected'] else f"❌ (attendu: {scenario['expected']})"
    print(f"{scenario['name']}: {dominant} {status}")
    print(f"  Distribution: {dict(counts)}\n")

# Test de conversion vers BigQuery
print("="*80)
print("🏗️  Test de conversion vers types BigQuery\n")

type_mappings = {
    'NULL': 'STRING',
    'BOOLEAN': 'BOOL',
    'INTEGER': 'INT64',
    'FLOAT': 'FLOAT64',
    'DATE': 'DATE',
    'DATETIME': 'DATETIME',
    'TIMESTAMP': 'TIMESTAMP',
    'STRING': 'STRING'
}

for internal_type, expected_bq in type_mappings.items():
    bq_type = detector.to_bigquery_type(internal_type)
    status = "✅" if bq_type == expected_bq else f"❌ (obtenu: {bq_type})"
    print(f"{internal_type:12} → {bq_type:12} {status}")

print("\n" + "="*80)
print("✅ Tests terminés!")
print("\n💡 Pour tester avec des vrais fichiers:")
print("   python pipeline_complete.py")
print("="*80 + "\n")
