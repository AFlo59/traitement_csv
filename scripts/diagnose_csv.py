"""
Script: Diagnostiquer les problèmes dans un CSV
Usage: python scripts/diagnose_csv.py <filepath>
"""

import sys
import csv
from collections import Counter

def diagnose_csv(filepath: str, delimiter: str = '|'):
    """Analyse détaillée des problèmes dans un CSV"""
    
    print(f"\n🔍 Diagnostic: {filepath}")
    print("="*80)
    
    # Lire en binaire pour détecter tous les problèmes
    with open(filepath, 'rb') as f:
        raw_data = f.read()
    
    # ANALYSE BINAIRE
    print("\n📊 Analyse binaire:")
    null_bytes = raw_data.count(b'\x00')
    print(f"  NULL bytes (0x00): {null_bytes}")
    
    # Caractères de contrôle (hors tab, newline, return)
    control_chars = {}
    for byte in raw_data:
        if byte < 0x20 and byte not in [0x09, 0x0A, 0x0D]:
            control_chars[byte] = control_chars.get(byte, 0) + 1
    
    if control_chars:
        print("  Caractères de contrôle détectés:")
        for byte, count in sorted(control_chars.items()):
            print(f"    0x{byte:02X}: {count} occurrences")
    
    # ANALYSE TEXTE
    text = raw_data.decode('utf-8', errors='replace')
    lines = text.split('\n')
    
    print(f"\n📝 Structure:")
    print(f"  Lignes totales: {len(lines)}")
    print(f"  Lignes vides: {sum(1 for l in lines if not l.strip())}")
    
    # BOM
    if text.startswith('\ufeff'):
        print("  ⚠️  BOM UTF-8 détecté")
    
    # Fins de ligne
    has_crlf = '\r\n' in text
    has_cr = '\r' in text.replace('\r\n', '')
    has_lf = '\n' in text.replace('\r\n', '')
    
    print(f"\n🔚 Fins de ligne:")
    print(f"  CRLF (\\r\\n): {'Oui' if has_crlf else 'Non'}")
    print(f"  CR (\\r): {'Oui' if has_cr else 'Non'}")
    print(f"  LF (\\n): {'Oui' if has_lf else 'Non'}")
    
    # ANALYSE COLONNES
    col_counts = Counter()
    quote_issues = []
    
    for i, line in enumerate(lines, 1):
        if not line.strip():
            continue
        
        num_cols = line.count(delimiter) + 1
        col_counts[num_cols] += 1
        
        # Vérifier quotes
        quote_count = line.count('"')
        if quote_count % 2 != 0:
            quote_issues.append((i, quote_count, line[:80]))
    
    print(f"\n📋 Distribution des colonnes:")
    for num_cols, count in sorted(col_counts.items(), key=lambda x: -x[1])[:10]:
        percentage = (count / sum(col_counts.values())) * 100
        print(f"  {num_cols} colonnes: {count} lignes ({percentage:.1f}%)")
    
    expected_cols = col_counts.most_common(1)[0][0] if col_counts else 0
    malformed = sum(count for num_cols, count in col_counts.items() if num_cols != expected_cols)
    
    if malformed > 0:
        print(f"  ⚠️  {malformed} lignes avec nombre de colonnes incorrect")
    
    # PROBLÈMES DE QUOTES
    if quote_issues:
        print(f"\n⚠️  Guillemets non appariés: {len(quote_issues)} lignes")
        print("  Premières occurrences:")
        for line_num, quote_count, preview in quote_issues[:5]:
            print(f"    Ligne {line_num}: {quote_count} guillemets - {preview}...")
    
    # TEST CSV PARSING
    print(f"\n🧪 Test csv.reader:")
    try:
        from io import StringIO
        csv_test = StringIO(text)
        reader = csv.reader(csv_test, delimiter=delimiter, quotechar='"')
        parsed_lines = 0
        for row in reader:
            parsed_lines += 1
        print(f"  ✅ {parsed_lines} lignes parsées avec succès")
    except csv.Error as e:
        print(f"  ❌ Erreur: {e}")
    
    # CARACTÈRES SPÉCIAUX DANS LES DONNÉES
    print(f"\n🔤 Caractères spéciaux à surveiller:")
    
    special_chars = {
        delimiter: f"Délimiteur '{delimiter}'",
        '"': "Guillemets doubles",
        "'": "Guillemets simples",
        '\\': "Backslash",
        '\t': "Tabulation",
    }
    
    for char, desc in special_chars.items():
        count = text.count(char)
        if count > 0:
            print(f"  {desc}: {count} occurrences")
    
    # ÉCHANTILLON DE LIGNES PROBLÉMATIQUES
    if malformed > 0:
        print(f"\n🔍 Échantillon de lignes problématiques:")
        shown = 0
        for i, line in enumerate(lines, 1):
            if not line.strip():
                continue
            num_cols = line.count(delimiter) + 1
            if num_cols != expected_cols and shown < 3:
                print(f"\n  Ligne {i} ({num_cols} colonnes au lieu de {expected_cols}):")
                print(f"    {line[:120]}...")
                shown += 1
    
    print("\n" + "="*80 + "\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/diagnose_csv.py <filepath> [delimiter]")
        sys.exit(1)
    
    filepath = sys.argv[1]
    delimiter = sys.argv[2] if len(sys.argv) > 2 else '|'
    
    diagnose_csv(filepath, delimiter)
