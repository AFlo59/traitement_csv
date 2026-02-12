"""
Module de détection du délimiteur CSV
Fonction: Détecter le délimiteur et compter les colonnes
"""

import csv
from typing import Dict, Tuple


def detect_delimiter(filepath: str) -> Dict:
    """
    Détecte le délimiteur CSV et compte les colonnes
    
    Args:
        filepath: Chemin du fichier CSV
        
    Returns:
        Dict avec le délimiteur et le nombre de colonnes
    """
    result = {
        'delimiter': ',',
        'column_count': 0,
        'confidence': 0,
        'tested_delimiters': {}
    }
    
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            # Lire les premières lignes
            sample_lines = [f.readline() for _ in range(5)]
            sample_text = ''.join(sample_lines)
        
        # Tester différents délimiteurs
        delimiters_to_test = [',', '|', '\t', ';']
        
        for delim in delimiters_to_test:
            col_counts = []
            
            for line in sample_lines:
                if line.strip():
                    try:
                        reader = csv.reader([line], delimiter=delim, quotechar='"')
                        row = next(reader)
                        col_counts.append(len(row))
                    except:
                        col_counts.append(0)
            
            # Vérifier la cohérence
            if col_counts:
                unique_counts = len(set(col_counts))
                avg_cols = sum(col_counts) / len(col_counts)
                
                result['tested_delimiters'][delim] = {
                    'avg_columns': avg_cols,
                    'consistency': unique_counts == 1
                }
                
                # Si toutes les lignes ont le même nombre de colonnes et > 1
                if unique_counts == 1 and col_counts[0] > 1:
                    if col_counts[0] > result['column_count']:
                        result['delimiter'] = delim
                        result['column_count'] = col_counts[0]
                        result['confidence'] = len(col_counts)
        
        delim_name = {
            ',': 'virgule',
            '|': 'pipe',
            '\t': 'tab',
            ';': 'point-virgule'
        }.get(result['delimiter'], result['delimiter'])
        
        print(f"🔍 Délimiteur détecté: '{result['delimiter']}' ({delim_name}) - {result['column_count']} colonnes")
        
    except Exception as e:
        print(f"❌ Erreur détection délimiteur: {str(e)}")
    
    return result


if __name__ == "__main__":
    # Test du module
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python -m modules.delimiter_detector <filepath>")
        sys.exit(1)
    
    filepath = sys.argv[1]
    result = detect_delimiter(filepath)
    
    print("\nRésultat détaillé:")
    print(f"  Délimiteur: '{result['delimiter']}'")
    print(f"  Colonnes: {result['column_count']}")
    print(f"  Confiance: {result['confidence']}")
    print("\nTests effectués:")
    for delim, info in result['tested_delimiters'].items():
        print(f"  '{delim}': {info}")
