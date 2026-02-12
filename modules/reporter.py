"""
Module de génération de rapports
Fonction: Créer des rapports détaillés de traitement
"""

import os
from datetime import datetime
from typing import List, Dict


def generate_report(results: List[Dict], output_dir: str = "data") -> Dict:
    """
    Génère un rapport détaillé de traitement
    
    Args:
        results: Liste des résultats de traitement
        output_dir: Dossier de destination du rapport
        
    Returns:
        Dict avec le chemin du rapport et les statistiques
    """
    report_result = {
        'success': False,
        'report_path': None,
        'total_files': len(results),
        'successful': 0,
        'failed': 0
    }
    
    try:
        os.makedirs(output_dir, exist_ok=True)
        
        # Compter les succès/échecs
        for result in results:
            if result.get('validation', {}).get('valid', False):
                report_result['successful'] += 1
            else:
                report_result['failed'] += 1
        
        # Générer le contenu du rapport
        lines = [
            "=" * 80,
            f"RAPPORT DE TRAITEMENT CSV - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "=" * 80,
            "",
            f"Fichiers traités: {report_result['total_files']}",
            f"Succès: {report_result['successful']}",
            f"Échecs: {report_result['failed']}",
            ""
        ]
        
        for result in results:
            filename = result.get('filename', 'Inconnu')
            lines.append(f"\n{'='*80}")
            lines.append(f"📄 {filename}")
            lines.append("=" * 80)
            
            # Téléchargement
            if 'download' in result:
                dl = result['download']
                if dl.get('success'):
                    lines.append(f"✅ Téléchargement: {dl.get('size_bytes', 0):,} bytes")
                else:
                    lines.append(f"❌ Téléchargement: {dl.get('error', 'Erreur inconnue')}")
            
            # Encodage
            if 'encoding' in result:
                enc = result['encoding']
                lines.append(f"📝 Encodage: {enc.get('encoding', 'N/A')} (confiance: {enc.get('confidence', 0):.0%})")
            
            # Délimiteur
            if 'delimiter' in result:
                delim = result['delimiter']
                lines.append(f"🔍 Délimiteur: '{delim.get('delimiter', ',')}' - {delim.get('column_count', 0)} colonnes")
            
            # Nettoyage
            if 'cleaning' in result:
                clean = result['cleaning']
                if clean.get('success'):
                    stats = clean.get('stats', {})
                    lines.append(f"🧹 Nettoyage:")
                    lines.append(f"   Lignes: {stats.get('original_lines', 0)} → {stats.get('cleaned_lines', 0)}")
                    lines.append(f"   Supprimées: {stats.get('removed_empty', 0)}")
                    lines.append(f"   Quotes corrigées: {stats.get('fixed_quotes', 0)}")
                    lines.append(f"   Newlines corrigées: {stats.get('fixed_newlines', 0)}")
            
            # Validation
            if 'validation' in result:
                val = result['validation']
                if val.get('valid'):
                    lines.append(f"✅ Validation: OK")
                    lines.append(f"   Lignes: {val.get('row_count', 0)}")
                    lines.append(f"   Colonnes: {val.get('column_count', 0)}")
                else:
                    lines.append(f"❌ Validation: ÉCHEC")
                    errors = val.get('errors', [])
                    for error in errors[:5]:
                        lines.append(f"   ⚠️  {error}")
            
            # Fichier final
            if 'output_path' in result:
                lines.append(f"📁 Fichier final: {result['output_path']}")
            
            lines.append("")
        
        lines.append("=" * 80)
        lines.append("FIN DU RAPPORT")
        lines.append("=" * 80)
        
        # Sauvegarder le rapport
        report_filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        report_path = os.path.join(output_dir, report_filename)
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        report_result['success'] = True
        report_result['report_path'] = report_path
        
        print(f"\n📊 Rapport généré: {report_path}")
        
    except Exception as e:
        print(f"❌ Erreur génération rapport: {str(e)}")
    
    return report_result


if __name__ == "__main__":
    # Test du module avec des données d'exemple
    sample_results = [
        {
            'filename': 'test.csv',
            'download': {'success': True, 'size_bytes': 1024},
            'encoding': {'encoding': 'utf-8', 'confidence': 1.0},
            'delimiter': {'delimiter': ',', 'column_count': 5},
            'cleaning': {
                'success': True,
                'stats': {
                    'original_lines': 100,
                    'cleaned_lines': 95,
                    'removed_empty': 5,
                    'fixed_quotes': 2,
                    'fixed_newlines': 1
                }
            },
            'validation': {'valid': True, 'row_count': 95, 'column_count': 5},
            'output_path': 'data/output/test.csv'
        }
    ]
    
    result = generate_report(sample_results)
    print(f"\nRésultat: {result}")
