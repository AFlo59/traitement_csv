"""
Script: Test des imports et modules de base
Usage: python test_imports.py
"""

import sys

print("🧪 Test des imports des modules\n")
print("="*80)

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
    print("✅ Tous les modules importés avec succès")
    print("\nModules disponibles:")
    print("  - download_file")
    print("  - detect_encoding, convert_to_utf8")
    print("  - detect_delimiter")
    print("  - detect_header")
    print("  - clean_csv")
    print("  - validate_csv")
    print("  - analyze_columns, DataTypeDetector")
    print("  - generate_bigquery_schema, save_schema")
    print("  - generate_report")
    print("\n" + "="*80)
except Exception as e:
    print(f"❌ Erreur d'import: {e}")
    sys.exit(1)
