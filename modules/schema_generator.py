"""
Module de génération de schéma BigQuery
Fonction: Générer un schéma BigQuery basé sur l'analyse des colonnes
"""

import json
import os
from typing import Dict, List, Optional


def generate_bigquery_schema(column_analysis: Dict, table_name: str = "table", 
                            custom_column_names: Optional[List[str]] = None,
                            has_header: bool = False) -> Dict:
    """
    Génère un schéma BigQuery SQL et JSON
    
    Args:
        column_analysis: Résultat de analyze_columns()
        table_name: Nom de la table
        custom_column_names: Noms personnalisés pour les colonnes (optionnel)
        has_header: True si le CSV a un en-tête (défaut: False)
        
    Returns:
        Dict avec le SQL de création et le schéma JSON
    """
    result = {
        'success': False,
        'table_name': table_name,
        'sql_create_staging': '',
        'sql_create_external': '',
        'sql_insert': '',
        'json_schema': [],
        'error': None
    }
    
    try:
        if not column_analysis.get('success') or not column_analysis.get('columns'):
            result['error'] = "Analyse de colonnes invalide"
            return result
        
        columns = column_analysis['columns']
        
        # Appliquer les noms personnalisés si fournis
        if custom_column_names:
            if len(custom_column_names) != len(columns):
                print(f"⚠️  {len(custom_column_names)} noms fournis pour {len(columns)} colonnes - utilisation partielle")
            
            for i, col in enumerate(columns):
                if i < len(custom_column_names):
                    col['name'] = custom_column_names[i]
        
        # Générer le schéma JSON
        json_schema = []
        for col in columns:
            field = {
                'name': col['name'],
                'type': col['bigquery_type'],
                # NULLABLE par défaut (l'échantillonnage peut ne pas capturer tous les NULL)
                'mode': 'NULLABLE'
            }
            json_schema.append(field)
        
        result['json_schema'] = json_schema
        
        # Générer le SQL de création de la table staging
        staging_fields = []
        for col in columns:
            # Tout en NULLABLE (échantillonnage peut manquer des NULL)
            staging_fields.append(f"    {col['name']}    {col['bigquery_type']}")
        
        # Ajouter les champs de métadonnées
        staging_fields.append("    _ingested_at    TIMESTAMP")
        staging_fields.append("    _source_file    STRING")
        
        sql_create_staging = f"""CREATE OR REPLACE TABLE staging.stg_{table_name} (
{',\n'.join(staging_fields)}
);"""
        
        result['sql_create_staging'] = sql_create_staging
        
        # Générer le SQL de création de la table externe (tout en STRING)
        external_fields = []
        for col in columns:
            external_fields.append(f"    {col['name']}    STRING")
        
        # Détecter le délimiteur utilisé
        delimiter = column_analysis.get('delimiter', ',')
        
        # Utiliser le nom de fichier original (avec casse)
        source_filename = column_analysis.get('source_filename', f"{table_name}.csv")
        
        # Déterminer skip_leading_rows selon la présence d'en-tête
        skip_rows = 1 if has_header else 0
        
        sql_create_external = f"""CREATE OR REPLACE EXTERNAL TABLE staging.ext_{table_name} (
{',\n'.join(external_fields)}
)
OPTIONS (
    format = 'CSV',
    uris = ['gs://your-bucket/landing/{source_filename}'],
    field_delimiter = '{delimiter}',
    skip_leading_rows = {skip_rows},
    quote = '"',
    allow_quoted_newlines = TRUE
);"""
        
        result['sql_create_external'] = sql_create_external
        
        # Générer le SQL d'insertion avec conversion de types
        insert_fields = []
        for col in columns:
            col_name = col['name']
            bq_type = col['bigquery_type']
            
            # Conversion appropriée selon le type
            if bq_type == 'INT64':
                insert_fields.append(f"    SAFE_CAST({col_name} AS INT64) AS {col_name}")
            elif bq_type == 'FLOAT64':
                insert_fields.append(f"    SAFE_CAST({col_name} AS FLOAT64) AS {col_name}")
            elif bq_type == 'BOOL':
                insert_fields.append(f"    SAFE_CAST({col_name} AS BOOL) AS {col_name}")
            elif bq_type == 'DATE':
                insert_fields.append(f"    SAFE.PARSE_DATE('%Y-%m-%d', {col_name}) AS {col_name}")
            elif bq_type == 'DATETIME':
                insert_fields.append(f"    SAFE.PARSE_DATETIME('%Y-%m-%d %H:%M:%S', {col_name}) AS {col_name}")
            elif bq_type == 'TIMESTAMP':
                insert_fields.append(f"    SAFE.PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S', {col_name}) AS {col_name}")
            else:  # STRING
                insert_fields.append(f"    {col_name}")
        
        # Ajouter les métadonnées
        insert_fields.append("    CURRENT_TIMESTAMP() AS _ingested_at")
        insert_fields.append(f"    '{source_filename}' AS _source_file")
        
        sql_insert = f"""INSERT INTO staging.stg_{table_name}
SELECT
{',\n'.join(insert_fields)}
FROM staging.ext_{table_name};"""
        
        result['sql_insert'] = sql_insert
        result['success'] = True
        
        print(f"✅ Schéma BigQuery généré pour {table_name}")
        print(f"   Colonnes: {len(columns)}")
        
    except Exception as e:
        result['error'] = str(e)
        print(f"❌ Erreur génération schéma: {str(e)}")
    
    return result


def save_schema(schema_result: Dict, output_dir: str = "data/schemas") -> Dict:
    """
    Sauvegarde le schéma dans des fichiers
    
    Args:
        schema_result: Résultat de generate_bigquery_schema()
        output_dir: Dossier de destination
        
    Returns:
        Dict avec les chemins des fichiers créés
    """
    import os
    
    result = {
        'success': False,
        'files': {},
        'error': None
    }
    
    try:
        os.makedirs(output_dir, exist_ok=True)
        
        table_name = schema_result['table_name']
        
        # Sauvegarder le SQL complet
        sql_file = os.path.join(output_dir, f"{table_name}_schema.sql")
        with open(sql_file, 'w', encoding='utf-8') as f:
            f.write("-- Table de staging\n")
            f.write(schema_result['sql_create_staging'])
            f.write("\n\n-- Table externe\n")
            f.write(schema_result['sql_create_external'])
            f.write("\n\n-- Insertion des données\n")
            f.write(schema_result['sql_insert'])
        
        result['files']['sql'] = sql_file
        
        # Sauvegarder le JSON schema
        json_file = os.path.join(output_dir, f"{table_name}_schema.json")
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(schema_result['json_schema'], f, indent=2)
        
        result['files']['json'] = json_file
        
        result['success'] = True
        
        print("💾 Schéma sauvegardé:")
        print(f"   SQL: {sql_file}")
        print(f"   JSON: {json_file}")
        
    except Exception as e:
        result['error'] = str(e)
        print(f"❌ Erreur sauvegarde schéma: {str(e)}")
    
    return result


if __name__ == "__main__":
    import sys
    from delimiter_detector import detect_delimiter
    from header_detector import detect_header
    from column_analyzer import analyze_columns
    
    if len(sys.argv) < 2:
        print("Usage: python -m modules.schema_generator <filepath> [table_name]")
        sys.exit(1)
    
    filepath = sys.argv[1]
    table_name = sys.argv[2] if len(sys.argv) > 2 else "table"
    
    # Pipeline complet
    print("🔍 Détection du délimiteur...")
    delim_info = detect_delimiter(filepath)
    
    print("\n📋 Détection de l'en-tête...")
    header_info = detect_header(filepath, delimiter=delim_info['delimiter'])
    
    print("\n📊 Analyse des colonnes...")
    analysis = analyze_columns(
        filepath,
        delimiter=delim_info['delimiter'],
        has_header=header_info['has_header']
    )
    
    # Ajouter le délimiteur au résultat
    analysis['delimiter'] = delim_info['delimiter']
    
    print("\n🏗️  Génération du schéma BigQuery...")
    schema = generate_bigquery_schema(analysis, table_name=table_name)
    
    if schema['success']:
        print(f"\n{'='*80}")
        print("SQL GÉNÉRÉ")
        print(f"{'='*80}\n")
        print(schema['sql_create_staging'])
        print("\n" + schema['sql_create_external'])
        print("\n" + schema['sql_insert'])
        
        # Sauvegarder
        save_result = save_schema(schema)
        
        if save_result['success']:
            print("\n✅ Fichiers générés avec succès!")
