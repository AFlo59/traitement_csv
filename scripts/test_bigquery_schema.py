"""
Script: Test du générateur de schéma BigQuery
Usage: python test_bigquery_schema.py
"""

import json
from modules import generate_bigquery_schema

print("🔍 Test du générateur de schéma BigQuery\n")
print("="*80 + "\n")

# Test avec données simulées
test_analysis = {
    'columns': [
        {'name': 'id', 'type': 'INTEGER'},
        {'name': 'name', 'type': 'STRING'},
        {'name': 'price', 'type': 'FLOAT'},
        {'name': 'created_at', 'type': 'DATETIME'}
    ],
    'source_filename': 'test_data.csv'
}

print("Génération du schéma pour:")
for col in test_analysis['columns']:
    print(f"  - {col['name']}: {col['type']}")
print()

try:
    result = generate_bigquery_schema(test_analysis, 'schemas', 'test_table')
    print("✅ Schéma généré avec succès")
    print("   Fichiers créés:")
    print(f"   - {result['sql_path']}")
    print(f"   - {result['json_path']}")
    
    # Vérifier le contenu JSON
    with open(result['json_path'], 'r', encoding='utf-8') as f:
        schema = json.load(f)
    
    print(f"\n   Nombre de colonnes: {len(schema)}")
    print(f"   Toutes NULLABLE: {all(col.get('mode') == 'NULLABLE' for col in schema)}")
    
except Exception as e:
    print(f"❌ Erreur: {e}")

print("\n" + "="*80 + "\n")
