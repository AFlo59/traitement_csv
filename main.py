"""
MAIN - Pipeline CSV vers BigQuery
Point d'entrée unique pour tous les traitements
"""

import sys
import os

# Ajouter le chemin des scripts
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))

from modules.downloader import download_file
from modules.encoder import convert_to_utf8
from modules.delimiter_detector import detect_delimiter
from modules.header_detector import detect_header
from modules.cleaner import clean_csv
from modules.validator import validate_csv
from modules.column_analyzer import analyze_columns
from modules.schema_generator import generate_bigquery_schema, save_schema
from modules.reporter import generate_report

from config import FILES, PROCESSING_CONFIG
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List


def process_file_complete(filename: str, url: str) -> Dict:
    """
    Pipeline complet: Download → UTF-8 → Detect → Clean → Analyze → Schema
    
    Args:
        filename: Nom du fichier CSV
        url: URL de téléchargement
        
    Returns:
        Dict avec tous les résultats du pipeline
    """
    result = {
        'filename': filename,
        'success': False
    }
    
    table_name = os.path.splitext(filename)[0].lower()
    
    print(f"\n{'='*80}")
    print(f"🔄 Pipeline: {filename}")
    print(f"{'='*80}")
    
    try:
        # 1. Téléchargement
        print("\n📥 [1/8] Téléchargement...")
        download_result = download_file(
            filename, 
            url, 
            output_dir="data/download",
            timeout=PROCESSING_CONFIG.get('timeout', 60)
        )
        result['download'] = download_result
        
        if not download_result['success']:
            return result
        
        # 2. Conversion UTF-8
        print("\n📝 [2/8] Conversion UTF-8...")
        encoding_result = convert_to_utf8(
            download_result['output_path'],
            output_dir="data/input"
        )
        result['encoding'] = encoding_result
        
        if not encoding_result['success']:
            return result
        
        # 3. Détection délimiteur
        print("\n🔍 [3/8] Détection délimiteur...")
        delimiter_result = detect_delimiter(encoding_result['output_path'])
        result['delimiter'] = delimiter_result
        
        # 4. Détection en-tête
        print("\n📋 [4/8] Détection en-tête...")
        header_result = detect_header(
            encoding_result['output_path'],
            delimiter=delimiter_result['delimiter']
        )
        result['header'] = header_result
        
        # 5. Nettoyage
        print("\n🧹 [5/8] Nettoyage CSV...")
        cleaning_result = clean_csv(
            encoding_result['output_path'],
            delimiter=delimiter_result['delimiter'],
            output_dir="data/output"
        )
        result['cleaning'] = cleaning_result
        
        if not cleaning_result['success']:
            return result
        
        # 6. Validation
        print("\n✅ [6/8] Validation...")
        validation_result = validate_csv(
            cleaning_result['output_path'],
            delimiter=delimiter_result['delimiter']
        )
        result['validation'] = validation_result
        result['output_path'] = cleaning_result['output_path']
        
        # 7. Analyse des colonnes (détection types de données)
        print("\n📊 [7/8] Analyse types de colonnes...")
        column_analysis = analyze_columns(
            cleaning_result['output_path'],
            delimiter=delimiter_result['delimiter'],
            has_header=header_result['has_header'],
            sample_size=0  # 0 = analyser TOUTES les lignes
        )
        result['column_analysis'] = column_analysis
        
        if column_analysis['success']:
            # 8. Génération schéma BigQuery
            print("\n🏗️  [8/8] Génération schéma BigQuery...")
            column_analysis['delimiter'] = delimiter_result['delimiter']
            column_analysis['source_filename'] = filename  # Nom original avec casse
            
            # Récupérer les noms de colonnes personnalisés depuis config
            from config import COLUMN_NAMES
            custom_names = COLUMN_NAMES.get(filename)
            
            schema_result = generate_bigquery_schema(
                column_analysis,
                table_name=table_name,
                custom_column_names=custom_names,
                has_header=header_result['has_header']
            )
            result['schema'] = schema_result
            
            if schema_result['success']:
                save_result = save_schema(schema_result, output_dir="data/schemas")
                result['schema_files'] = save_result
        
        result['success'] = validation_result['valid']
        
        if result['success']:
            print(f"\n✅ {filename} - Pipeline terminé avec succès!")
        else:
            print(f"\n⚠️  {filename} - Terminé avec avertissements")
        
    except Exception as e:
        result['error'] = str(e)
        print(f"\n❌ Erreur {filename}: {str(e)}")
    
    return result


def process_all_files(files: Dict[str, str], max_workers: int = 3) -> List[Dict]:
    """Traite plusieurs fichiers en parallèle"""
    results = []
    
    print(f"\n🚀 Pipeline complet pour {len(files)} fichiers")
    print(f"   Workers: {max_workers}")
    print("   Download → UTF-8 → Detect → Clean → Validate → Analyze → Schema\n")
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(process_file_complete, fname, url): fname
            for fname, url in files.items()
        }
        
        for future in as_completed(futures):
            results.append(future.result())
    
    return results


def show_menu():
    """Affiche le menu interactif"""
    print("\n" + "="*80)
    print("🎯 TRAITEMENT CSV → BIGQUERY")
    print("   Architecture modulaire")
    print("="*80)
    print("\nQue voulez-vous faire?\n")
    print("  1. 🚀 Pipeline complet automatique (tous les fichiers)")
    print("  2. 📊 Analyser un fichier spécifique")
    print("  3. 🔧 Utiliser les scripts individuels")
    print("  4. ❓ Aide")
    print("  5. 🚪 Quitter")
    print("\n" + "="*80)


def run_pipeline():
    """Exécute le pipeline complet"""
    results = process_all_files(
        FILES,
        max_workers=PROCESSING_CONFIG.get('max_workers', 3)
    )
    
    # Générer le rapport
    report_result = generate_report(results, output_dir="data")
    
    # Résumé
    print("\n" + "="*80)
    print("📊 RÉSUMÉ FINAL")
    print("="*80)
    print(f"Fichiers traités: {report_result['total_files']}")
    print(f"✅ Succès: {report_result['successful']}")
    print(f"❌ Échecs: {report_result['failed']}")
    
    schema_count = sum(1 for r in results if r.get('schema', {}).get('success'))
    print(f"🏗️  Schémas générés: {schema_count}")
    
    if report_result['successful'] > 0:
        print("\n✨ CSV prêts: data/output/")
    if schema_count > 0:
        print("✨ Schémas: data/schemas/")
    if report_result['report_path']:
        print(f"📄 Rapport: {report_result['report_path']}")
    
    print("\n💡 Upload GCS: gsutil -m cp data/output/*.csv gs://your-bucket/landing/")
    print("="*80 + "\n")


def show_help():
    """Affiche l'aide"""
    print("\n" + "="*80)
    print("📚 AIDE - UTILISATION")
    print("="*80)
    print("\n📁 Structure:")
    print("  modules/     - Modules réutilisables")
    print("  scripts/     - Scripts individuels")
    print("  data/        - Données (download/input/output/schemas)")
    print("\n🔧 Scripts individuels (dans scripts/):")
    print("  python scripts/download.py <file> <url>")
    print("  python scripts/convert_utf8.py <file>")
    print("  python scripts/detect_delimiter.py <file>")
    print("  python scripts/detect_header.py <file>")
    print("  python scripts/clean.py <file>")
    print("  python scripts/validate.py <file>")
    print("  python scripts/analyze_types.py <file>")
    print("  python scripts/generate_schema.py <file> <table>")
    print("\n📖 Documentation complète: voir GUIDE.md")
    print("="*80 + "\n")


def main():
    """Point d'entrée principal"""
    
    # Mode non-interactif si arguments fournis
    if len(sys.argv) > 1:
        if sys.argv[1] == '--auto' or sys.argv[1] == '-a':
            print("\n🤖 Mode automatique\n")
            run_pipeline()
            return
        elif sys.argv[1] == '--help' or sys.argv[1] == '-h':
            show_help()
            return
    
    # Mode interactif
    while True:
        show_menu()
        choice = input("\nVotre choix (1-5): ").strip()
        
        if choice == '1':
            run_pipeline()
            input("\nAppuyez sur Entrée pour continuer...")
        
        elif choice == '2':
            print("\n📊 Analyse d'un fichier")
            filepath = input("Chemin du fichier: ").strip()
            if os.path.exists(filepath):
                from scripts.analyze_csv import analyze_csv_file
                analyze_csv_file(filepath)
            else:
                print(f"❌ Fichier introuvable: {filepath}")
            input("\nAppuyez sur Entrée pour continuer...")
        
        elif choice == '3':
            show_help()
            input("\nAppuyez sur Entrée pour continuer...")
        
        elif choice == '4':
            show_help()
            input("\nAppuyez sur Entrée pour continuer...")
        
        elif choice == '5':
            print("\n👋 Au revoir!\n")
            break
        
        else:
            print("\n❌ Choix invalide")
            input("\nAppuyez sur Entrée pour continuer...")


if __name__ == "__main__":
    main()
