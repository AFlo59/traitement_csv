"""
Module d'analyse de colonnes CSV
Fonction: Analyser chaque colonne et détecter le type de données dominant
"""

import csv
import re
from datetime import datetime
from typing import Dict, List, Tuple
from collections import Counter


class DataTypeDetector:
    """Détecteur de type de données avec hiérarchie"""
    
    # Hiérarchie des types (du plus bas au plus élevé)
    TYPE_HIERARCHY = {
        'NULL': 0,
        'BOOLEAN': 1,
        'INTEGER': 2,
        'FLOAT': 3,
        'DATE': 4,
        'DATETIME': 5,
        'TIMESTAMP': 6,
        'STRING': 7  # STRING peut tout contenir
    }
    
    # Mapping vers types BigQuery
    BIGQUERY_TYPES = {
        'NULL': 'STRING',
        'BOOLEAN': 'BOOL',
        'INTEGER': 'INT64',
        'FLOAT': 'FLOAT64',
        'DATE': 'DATE',
        'DATETIME': 'DATETIME',
        'TIMESTAMP': 'TIMESTAMP',
        'STRING': 'STRING'
    }
    
    @staticmethod
    def detect_value_type(value: str) -> str:
        """Détecte le type d'une valeur individuelle"""
        if not value or value.strip() == '':
            return 'NULL'
        
        value = value.strip()
        
        # NULL explicites
        if value.upper() in ('NULL', 'NONE', 'N/A', 'NA', '#N/A', 'NAN'):
            return 'NULL'
        
        # BOOLEAN
        if value.upper() in ('TRUE', 'FALSE', 'YES', 'NO', 'Y', 'N', '1', '0', 'T', 'F'):
            if value.upper() in ('TRUE', 'FALSE', 'YES', 'NO', 'Y', 'N', 'T', 'F'):
                return 'BOOLEAN'
        
        # INTEGER
        if re.match(r'^-?\d+$', value):
            return 'INTEGER'
        
        # FLOAT
        if re.match(r'^-?\d+\.\d+$', value) or re.match(r'^-?\d+\.?\d*[eE][+-]?\d+$', value):
            return 'FLOAT'
        
        # DATE (YYYY-MM-DD, DD/MM/YYYY, etc.)
        date_patterns = [
            r'^\d{4}-\d{2}-\d{2}$',  # 2024-01-15
            r'^\d{2}/\d{2}/\d{4}$',  # 15/01/2024
            r'^\d{2}-\d{2}-\d{4}$',  # 15-01-2024
        ]
        for pattern in date_patterns:
            if re.match(pattern, value):
                return 'DATE'
        
        # DATETIME (avec heure)
        datetime_patterns = [
            r'^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}$',  # 2024-01-15 10:30:00
            r'^\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2}:\d{2}$',  # 15/01/2024 10:30:00
        ]
        for pattern in datetime_patterns:
            if re.match(pattern, value):
                return 'DATETIME'
        
        # TIMESTAMP (avec timezone ou milliseconds)
        timestamp_patterns = [
            r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}',  # ISO format
            r'^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d+',  # Avec millisecondes
        ]
        for pattern in timestamp_patterns:
            if re.match(pattern, value):
                return 'TIMESTAMP'
        
        # Par défaut STRING
        return 'STRING'
    
    @staticmethod
    def get_dominant_type(types: List[str]) -> Tuple[str, Dict]:
        """
        Détermine le type dominant basé sur la fréquence et la hiérarchie
        
        Stratégie:
        1. Ignorer les NULL
        2. Si un type représente > 80% des valeurs non-NULL, c'est le type dominant
        3. Sinon, prendre le type le plus élevé dans la hiérarchie qui représente > 10%
        4. En dernier recours, STRING
        """
        # Filtrer les NULL
        non_null_types = [t for t in types if t != 'NULL']
        
        if not non_null_types:
            return 'STRING', {'NULL': len(types)}
        
        # Compter les occurrences
        type_counts = Counter(non_null_types)
        total_non_null = len(non_null_types)
        
        # Calculer les pourcentages
        type_percentages = {
            t: (count / total_non_null * 100) for t, count in type_counts.items()
        }
        
        # Stratégie 1: Type dominant > 80%
        for dtype, percentage in type_percentages.items():
            if percentage > 80:
                return dtype, type_counts
        
        # Stratégie 2: Type le plus élevé avec > 10%
        eligible_types = [
            (dtype, DataTypeDetector.TYPE_HIERARCHY[dtype])
            for dtype, percentage in type_percentages.items()
            if percentage > 10
        ]
        
        if eligible_types:
            # Prendre le type le plus élevé (mais pas STRING si possible)
            eligible_types.sort(key=lambda x: x[1], reverse=True)
            
            # Si STRING n'est pas le seul, ignorer STRING
            non_string_types = [t for t in eligible_types if t[0] != 'STRING']
            if non_string_types:
                return non_string_types[0][0], type_counts
            
            return eligible_types[0][0], type_counts
        
        # Stratégie 3: Type le plus fréquent
        most_common = type_counts.most_common(1)[0][0]
        return most_common, type_counts
    
    @staticmethod
    def to_bigquery_type(internal_type: str) -> str:
        """Convertit le type interne en type BigQuery"""
        return DataTypeDetector.BIGQUERY_TYPES.get(internal_type, 'STRING')


def analyze_columns(filepath: str, delimiter: str = ',', has_header: bool = True, 
                   sample_size: int = 1000) -> Dict:
    """
    Analyse chaque colonne du CSV et détermine le type de données
    
    Args:
        filepath: Chemin du fichier CSV
        delimiter: Délimiteur du CSV
        has_header: Si la première ligne est un en-tête
        sample_size: Nombre de lignes à analyser (0 = toutes)
        
    Returns:
        Dict avec l'analyse de chaque colonne
    """
    result = {
        'success': False,
        'filepath': filepath,
        'columns': [],
        'row_count': 0,
        'error': None
    }
    
    try:
        detector = DataTypeDetector()
        
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            reader = csv.reader(f, delimiter=delimiter, quotechar='"')
            
            # Lire première ligne
            first_row = next(reader)
            column_count = len(first_row)
            
            # Initialiser les colonnes
            if has_header:
                column_names = first_row
            else:
                column_names = [f'column_{i}' for i in range(column_count)]
            
            # Initialiser les collecteurs de types
            column_types = [[] for _ in range(column_count)]
            
            # Analyser les lignes
            row_count = 0
            for i, row in enumerate(reader):
                # Analyser TOUTES les lignes (pas de limite sample_size)
                
                row_count += 1
                
                # Progression tous les 10000 lignes
                if row_count % 10000 == 0:
                    print(f"   📊 Analysé: {row_count} lignes...")
                
                # Analyser chaque valeur
                for col_idx, value in enumerate(row):
                    if col_idx < column_count:
                        value_type = detector.detect_value_type(value)
                        column_types[col_idx].append(value_type)
            
            result['row_count'] = row_count
            
            # Analyser chaque colonne
            for col_idx in range(column_count):
                col_name = column_names[col_idx]
                types = column_types[col_idx]
                
                if not types:
                    # Colonne vide
                    result['columns'].append({
                        'name': col_name,
                        'index': col_idx,
                        'dominant_type': 'STRING',
                        'bigquery_type': 'STRING',
                        'type_distribution': {},
                        'null_count': 0,
                        'null_percentage': 0.0
                    })
                    continue
                
                # Déterminer le type dominant
                dominant_type, type_counts = detector.get_dominant_type(types)
                bigquery_type = detector.to_bigquery_type(dominant_type)
                
                # Statistiques
                null_count = types.count('NULL')
                null_percentage = (null_count / len(types) * 100) if types else 0
                
                # Distribution des types
                type_distribution = {}
                for dtype, count in type_counts.items():
                    percentage = (count / len(types) * 100) if types else 0
                    type_distribution[dtype] = {
                        'count': count,
                        'percentage': percentage
                    }
                
                result['columns'].append({
                    'name': col_name,
                    'index': col_idx,
                    'dominant_type': dominant_type,
                    'bigquery_type': bigquery_type,
                    'type_distribution': type_distribution,
                    'null_count': null_count,
                    'null_percentage': null_percentage,
                    'sample_size': len(types)
                })
                
                print(f"📊 {col_name}: {bigquery_type} "
                      f"({null_percentage:.1f}% NULL, {len(types)} valeurs)")
            
            result['success'] = True
            
        print(f"\n✅ Analyse terminée: {len(result['columns'])} colonnes, {row_count} lignes analysées")
        
    except Exception as e:
        result['error'] = str(e)
        print(f"❌ Erreur analyse colonnes: {str(e)}")
    
    return result


if __name__ == "__main__":
    import sys
    from delimiter_detector import detect_delimiter
    from header_detector import detect_header
    
    if len(sys.argv) < 2:
        print("Usage: python -m modules.column_analyzer <filepath> [sample_size]")
        sys.exit(1)
    
    filepath = sys.argv[1]
    sample_size = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    
    # Détecter délimiteur
    delim_info = detect_delimiter(filepath)
    
    # Détecter en-tête
    header_info = detect_header(filepath, delimiter=delim_info['delimiter'])
    
    # Analyser colonnes
    result = analyze_columns(
        filepath,
        delimiter=delim_info['delimiter'],
        has_header=header_info['has_header'],
        sample_size=sample_size
    )
    
    print(f"\n{'='*80}")
    print("DÉTAILS PAR COLONNE")
    print(f"{'='*80}")
    
    for col in result['columns']:
        print(f"\n{col['name']} (#{col['index']})")
        print(f"  Type dominant: {col['dominant_type']} → BigQuery: {col['bigquery_type']}")
        print(f"  NULL: {col['null_count']} ({col['null_percentage']:.1f}%)")
        print("  Distribution des types:")
        for dtype, stats in col['type_distribution'].items():
            print(f"    {dtype}: {stats['count']} ({stats['percentage']:.1f}%)")
