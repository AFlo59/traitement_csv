"""
Module de détection d'en-tête CSV
Fonction: Détecter si la première ligne est un en-tête
"""

import csv
import re
from typing import Dict


def detect_header(filepath: str, delimiter: str = ',') -> Dict:
    """
    Détecte si la première ligne est un en-tête ou des données
    
    Stratégie:
    - Si première ligne contient seulement des strings sans chiffres = en-tête probable
    - Si première ligne a des patterns différents du reste = en-tête
    - Si toutes les valeurs sont uniques = en-tête probable
    
    Args:
        filepath: Chemin du fichier CSV
        delimiter: Délimiteur du CSV
        
    Returns:
        Dict avec le résultat de détection
    """
    result = {
        'has_header': True,
        'confidence': 0.0,
        'first_row': [],
        'reasons': []
    }
    
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            reader = csv.reader(f, delimiter=delimiter, quotechar='"')
            
            first_row = next(reader)
            result['first_row'] = first_row
            
            # Lire quelques lignes de données
            data_rows = []
            for i, row in enumerate(reader):
                if i >= 10:  # Analyser 10 lignes
                    break
                if len(row) == len(first_row):
                    data_rows.append(row)
            
            if not data_rows:
                result['has_header'] = False
                result['confidence'] = 0.5
                result['reasons'].append("Pas assez de données pour analyser")
                return result
            
            score = 0
            max_score = 0
            
            # Test 1: Première ligne ne contient pas de chiffres
            max_score += 3
            non_numeric_count = sum(1 for val in first_row if not re.search(r'\d', str(val)))
            if non_numeric_count == len(first_row) and len(first_row) > 0:
                score += 3
                result['reasons'].append("Première ligne sans chiffres")
            
            # Test 2: Première ligne a des valeurs uniques
            max_score += 2
            if len(first_row) == len(set(first_row)):
                score += 2
                result['reasons'].append("Toutes les valeurs uniques dans première ligne")
            
            # Test 3: Types de données différents entre première ligne et données
            max_score += 2
            type_diff_count = 0
            for col_idx in range(len(first_row)):
                first_val = first_row[col_idx]
                data_vals = [row[col_idx] for row in data_rows if col_idx < len(row)]
                
                # Si première ligne est string et données sont numériques
                if not re.match(r'^-?\d+\.?\d*$', first_val) and data_vals:
                    numeric_data = sum(1 for v in data_vals if re.match(r'^-?\d+\.?\d*$', v))
                    if numeric_data > len(data_vals) * 0.5:
                        type_diff_count += 1
            
            if type_diff_count >= len(first_row) * 0.3:
                score += 2
                result['reasons'].append(f"Différence de types entre en-tête et données ({type_diff_count} colonnes)")
            
            # Test 4: Longueur des valeurs
            max_score += 1
            avg_first_len = sum(len(str(v)) for v in first_row) / len(first_row) if first_row else 0
            avg_data_lens = []
            for row in data_rows:
                avg_data_lens.append(sum(len(str(v)) for v in row) / len(row) if row else 0)
            avg_data_len = sum(avg_data_lens) / len(avg_data_lens) if avg_data_lens else 0
            
            if avg_first_len < avg_data_len * 0.8:
                score += 1
                result['reasons'].append("Première ligne plus courte que les données")
            
            # Calculer la confiance
            result['confidence'] = score / max_score if max_score > 0 else 0.5
            result['has_header'] = result['confidence'] > 0.5
            
            status = "✅" if result['has_header'] else "❌"
            print(f"{status} En-tête détecté: {result['has_header']} (confiance: {result['confidence']:.0%})")
            
    except Exception as e:
        print(f"❌ Erreur détection en-tête: {str(e)}")
        result['has_header'] = True  # Par défaut, on suppose un en-tête
        result['confidence'] = 0.5
    
    return result


if __name__ == "__main__":
    import sys
    from delimiter_detector import detect_delimiter
    
    if len(sys.argv) < 2:
        print("Usage: python -m modules.header_detector <filepath>")
        sys.exit(1)
    
    filepath = sys.argv[1]
    
    # Détecter d'abord le délimiteur
    delim_info = detect_delimiter(filepath)
    
    # Détecter l'en-tête
    result = detect_header(filepath, delimiter=delim_info['delimiter'])
    
    print("\nRésultat:")
    print(f"  En-tête: {result['has_header']}")
    print(f"  Confiance: {result['confidence']:.0%}")
    print(f"  Première ligne: {result['first_row'][:5]}...")
    print("\nRaisons:")
    for reason in result['reasons']:
        print(f"  - {reason}")
