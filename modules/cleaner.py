"""
Module de nettoyage CSV
Fonction: Nettoyer et normaliser le contenu CSV
"""

import os
from typing import Dict


def clean_csv(input_path: str, delimiter: str = ',', output_dir: str = "data/output") -> Dict:
    """
    Nettoie un fichier CSV pour BigQuery
    
    Args:
        input_path: Chemin du fichier source
        delimiter: Délimiteur du CSV
        output_dir: Dossier de destination
        
    Returns:
        Dict avec les statistiques de nettoyage
    """
    result = {
        'success': False,
        'input_path': input_path,
        'output_path': None,
        'stats': {
            'original_lines': 0,
            'cleaned_lines': 0,
            'removed_empty': 0,
            'fixed_quotes': 0,
            'fixed_newlines': 0,
            'delimiter': delimiter
        },
        'error': None
    }
    
    try:
        os.makedirs(output_dir, exist_ok=True)
        
        # ÉTAPE 1: Lire et analyser le fichier complet (100% des données)
        with open(input_path, 'rb') as f:
            raw_data = f.read()
        
        # Détecter les problèmes
        needs_cleaning = False
        null_bytes_count = raw_data.count(b'\x00')
        
        if null_bytes_count > 0:
            print(f"   ⚠️  Détecté: {null_bytes_count} caractères NULL")
            needs_cleaning = True
        
        # Décoder pour analyse texte
        text = raw_data.decode('utf-8', errors='replace')
        
        # Détecter BOM
        has_bom = text.startswith('\ufeff')
        if has_bom:
            print("   ⚠️  Détecté: BOM UTF-8")
            needs_cleaning = True
        
        # Détecter fins de ligne mixtes
        has_crlf = '\r\n' in text
        has_cr = '\r' in text.replace('\r\n', '')
        if has_crlf or has_cr:
            print("   ⚠️  Détecté: Fins de ligne mixtes")
            needs_cleaning = True
        
        lines = text.split('\n')
        result['stats']['original_lines'] = len(lines)
        
        # ÉTAPE 2: Analyser structure CSV (colonnes) sur TOUTES les lignes
        from collections import Counter
        col_counts = []
        
        for line in lines:
            if line.strip():
                col_counts.append(line.count(delimiter) + 1)
        
        expected_cols = None
        malformed_lines = 0
        
        if col_counts:
            expected_cols = Counter(col_counts).most_common(1)[0][0]
            malformed_lines = sum(1 for c in col_counts if c != expected_cols)
            
            if malformed_lines > 0:
                print(f"   ⚠️  Détecté: {malformed_lines} lignes avec colonnes incorrectes")
                needs_cleaning = True
        
        # ÉTAPE 3: Analyser les guillemets sur TOUTES les lignes
        import csv
        from io import StringIO
        
        quote_errors = 0
        unmatched_quotes_lines = []
        
        # Détecter les guillemets non appariés ligne par ligne
        for i, line in enumerate(lines, 1):
            if not line.strip():
                continue
            quote_count = line.count('"') - line.count('\\"')
            if quote_count % 2 != 0:
                unmatched_quotes_lines.append(i)
        
        if unmatched_quotes_lines:
            print(f"   ⚠️  Détecté: {len(unmatched_quotes_lines)} lignes avec guillemets impairs")
            needs_cleaning = True
            quote_errors = len(unmatched_quotes_lines)
        
        # Test global de parsing CSV
        try:
            csv_test = StringIO(text)
            reader = csv.reader(csv_test, delimiter=delimiter, quotechar='"')
            for _ in reader:
                pass
        except csv.Error as e:
            if quote_errors == 0:
                print("   ⚠️  Détecté: Erreurs de parsing CSV")
                needs_cleaning = True
                quote_errors = 1
        
        # ÉTAPE 4: Appliquer corrections UNIQUEMENT si nécessaire
        if not needs_cleaning:
            print("   ✅ Aucune correction nécessaire - copie directe")
            # Copier directement le fichier
            filename = os.path.basename(input_path)
            output_path = os.path.join(output_dir, filename)
            
            with open(output_path, 'wb') as f:
                f.write(raw_data)
            
            result['success'] = True
            result['output_path'] = output_path
            result['stats']['cleaned_lines'] = len(lines)
            
            stats = result['stats']
            print(f"🧹 Nettoyé: {filename}")
            print(f"   {stats['original_lines']} → {stats['cleaned_lines']} lignes")
            print("   Supprimées: 0, Quotes: 0, Newlines: 0")
            
            return result
        
        # === CORRECTIONS NÉCESSAIRES ===
        print("   🔧 Application des corrections...")
        
        # Supprimer NULL bytes si nécessaire
        if null_bytes_count > 0:
            cleaned_bytes = bytearray()
            for byte in raw_data:
                if byte == 0x09 or byte == 0x0A or byte == 0x0D or byte >= 0x20:
                    cleaned_bytes.append(byte)
            text = cleaned_bytes.decode('utf-8', errors='replace')
        
        # Supprimer BOM si nécessaire
        if has_bom:
            text = text[1:]
        
        # Normaliser fins de ligne si nécessaire
        if has_crlf or has_cr:
            text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        lines = text.split('\n')
        
        # ÉTAPE 5: Traiter les lignes
        cleaned_lines = []
        i = 0
        fixed_columns = 0
        
        while i < len(lines):
            line = lines[i].strip()
            
            # Ignorer les lignes vides
            if not line:
                result['stats']['removed_empty'] += 1
                i += 1
                continue
            
            # 1. Corriger les guillemets impairs AVANT le parsing
            quote_count = line.count('"') - line.count('\\"')
            
            if quote_count % 2 != 0:
                # Option A: Fusionner avec ligne suivante si quote non fermée
                if i + 1 < len(lines) and lines[i + 1].strip():
                    next_line = lines[i + 1].strip()
                    # Vérifier si la fusion résout le problème
                    merged = line + ' ' + next_line
                    merged_quotes = merged.count('"') - merged.count('\\"')
                    
                    if merged_quotes % 2 == 0:
                        line = merged
                        result['stats']['fixed_newlines'] += 1
                        i += 2
                    else:
                        # Option B: Échapper tous les guillemets
                        line = line.replace('"', '""')
                        result['stats']['fixed_quotes'] += 1
                        i += 1
                else:
                    # Option B: Échapper les guillemets
                    line = line.replace('"', '""')
                    result['stats']['fixed_quotes'] += 1
                    i += 1
            else:
                i += 1
            
            # 2. Détecter délimiteur dans des champs quotés incorrectement
            # Si une ligne a trop de colonnes et contient des guillemets, 
            # c'est probablement un problème d'échappement
            if expected_cols:
                cols = line.split(delimiter)
                if len(cols) > expected_cols:
                    # Vérifier si c'est un problème de quotes
                    if '"' in line:
                        # Tenter de re-parser avec csv.reader
                        try:
                            from io import StringIO
                            test_reader = csv.reader(StringIO(line), delimiter=delimiter, quotechar='"')
                            parsed_cols = next(test_reader)
                            
                            if len(parsed_cols) == expected_cols:
                                # Le parsing CSV résout le problème
                                line = delimiter.join(parsed_cols)
                            else:
                                # Tronquer aux N premières colonnes
                                line = delimiter.join(cols[:expected_cols])
                                fixed_columns += 1
                        except:
                            # Tronquer aux N premières colonnes
                            line = delimiter.join(cols[:expected_cols])
                            fixed_columns += 1
                    else:
                        # Pas de quotes, tronquer directement
                        line = delimiter.join(cols[:expected_cols])
                        fixed_columns += 1
            
            cleaned_lines.append(line)
        
        if fixed_columns > 0:
            result['stats']['fixed_columns'] = fixed_columns
        
        result['stats']['cleaned_lines'] = len(cleaned_lines)
        
        # Reconstruire le CSV
        cleaned_text = '\n'.join(cleaned_lines)
        
        # Ajouter newline final si absent
        if cleaned_text and not cleaned_text.endswith('\n'):
            cleaned_text += '\n'
        
        # ÉTAPE 6: Réécrire avec csv.writer si erreurs de quotes détectées
        if quote_errors > 0:
            try:
                csv_input = StringIO(cleaned_text)
                reader = csv.reader(csv_input, delimiter=delimiter, quotechar='"')
                rows = list(reader)
                
                csv_output = StringIO()
                writer = csv.writer(csv_output, delimiter=delimiter, quotechar='"', 
                                  quoting=csv.QUOTE_MINIMAL, lineterminator='\n')
                writer.writerows(rows)
                
                cleaned_text = csv_output.getvalue()
                print("   ✅ CSV réécrit avec quotes normalisées")
                
            except Exception as e:
                print(f"   ⚠️  Réécriture échouée: {e}")
        
        # Sauvegarder
        filename = os.path.basename(input_path)
        output_path = os.path.join(output_dir, filename)
        
        with open(output_path, 'w', encoding='utf-8', newline='') as f:
            f.write(cleaned_text)
        
        result['success'] = True
        result['output_path'] = output_path
        
        stats = result['stats']
        print(f"🧹 Nettoyé: {filename}")
        print(f"   {stats['original_lines']} → {stats['cleaned_lines']} lignes")
        
        fixes = []
        fixes.append(f"Supprimées: {stats['removed_empty']}")
        fixes.append(f"Quotes: {stats['fixed_quotes']}")
        fixes.append(f"Newlines: {stats['fixed_newlines']}")
        if stats.get('fixed_columns', 0) > 0:
            fixes.append(f"Colonnes: {stats['fixed_columns']}")
        
        print(f"   {', '.join(fixes)}")
        
    except Exception as e:
        result['error'] = str(e)
        print(f"❌ Erreur nettoyage: {str(e)}")
    
    return result


if __name__ == "__main__":
    # Test du module
    import sys
    from .delimiter_detector import detect_delimiter
    
    if len(sys.argv) < 2:
        print("Usage: python -m modules.cleaner <filepath>")
        sys.exit(1)
    
    filepath = sys.argv[1]
    
    # Détecter d'abord le délimiteur
    delim_info = detect_delimiter(filepath)
    
    # Nettoyer
    result = clean_csv(filepath, delimiter=delim_info['delimiter'])
    print(f"\nRésultat: {result}")
