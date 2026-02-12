"""
Module de validation CSV
Fonction: Valider la structure et l'intégrité du CSV
"""

import csv
from typing import Dict


def validate_csv(filepath: str, delimiter: str = ',', max_errors: int = 10) -> Dict:
    """
    Valide la structure d'un fichier CSV
    
    Args:
        filepath: Chemin du fichier CSV
        delimiter: Délimiteur du CSV
        max_errors: Nombre maximum d'erreurs à reporter
        
    Returns:
        Dict avec le statut de validation
    """
    result = {
        'valid': True,
        'filepath': filepath,
        'row_count': 0,
        'column_count': 0,
        'errors': [],
        'warnings': [],
        'delimiter': delimiter
    }
    
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            reader = csv.reader(f, delimiter=delimiter, quotechar='"')
            
            # Lire l'en-tête
            try:
                header = next(reader)
                result['column_count'] = len(header)
                result['row_count'] = 1
            except StopIteration:
                result['valid'] = False
                result['errors'].append("Fichier vide")
                return result
            
            # Valider les lignes
            for i, row in enumerate(reader, start=2):
                result['row_count'] += 1
                
                # Vérifier le nombre de colonnes
                if len(row) != result['column_count']:
                    if len(result['errors']) < max_errors:
                        result['errors'].append(
                            f"Ligne {i}: {len(row)} colonnes au lieu de {result['column_count']}"
                        )
                    result['valid'] = False
                
                # Limiter le nombre d'erreurs
                if len(result['errors']) >= max_errors:
                    result['errors'].append(f"... (limite de {max_errors} erreurs atteinte)")
                    break
            
            # Avertissements
            if result['row_count'] < 2:
                result['warnings'].append("Fichier ne contient que l'en-tête")
            
            if result['column_count'] < 2:
                result['warnings'].append("Une seule colonne détectée")
        
        if result['valid']:
            print(f"✅ Validation OK: {result['row_count']} lignes, {result['column_count']} colonnes")
        else:
            print(f"❌ Validation échouée: {len(result['errors'])} erreur(s)")
            for error in result['errors'][:3]:
                print(f"   {error}")
        
    except Exception as e:
        result['valid'] = False
        result['errors'].append(f"Erreur de validation: {str(e)}")
        print(f"❌ Erreur validation: {str(e)}")
    
    return result


if __name__ == "__main__":
    # Test du module
    import sys
    from .delimiter_detector import detect_delimiter
    
    if len(sys.argv) < 2:
        print("Usage: python -m modules.validator <filepath>")
        sys.exit(1)
    
    filepath = sys.argv[1]
    
    # Détecter d'abord le délimiteur
    delim_info = detect_delimiter(filepath)
    
    # Valider
    result = validate_csv(filepath, delimiter=delim_info['delimiter'])
    
    print("\nRésultat détaillé:")
    print(f"  Valide: {result['valid']}")
    print(f"  Lignes: {result['row_count']}")
    print(f"  Colonnes: {result['column_count']}")
    
    if result['errors']:
        print(f"\nErreurs ({len(result['errors'])}):")
        for error in result['errors']:
            print(f"  - {error}")
    
    if result['warnings']:
        print(f"\nAvertissements ({len(result['warnings'])}):")
        for warning in result['warnings']:
            print(f"  - {warning}")
