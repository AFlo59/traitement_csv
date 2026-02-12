"""
Script: Vérifier l'encodage et BOM des fichiers CSV
Usage: python check_encoding.py [directory]
"""

import sys
import os
import chardet


def check_file_encoding(filepath: str) -> dict:
    """Vérifie l'encodage et la présence de BOM"""
    
    with open(filepath, 'rb') as f:
        raw = f.read(10000)  # Lire les premiers 10KB
    
    result = {
        'file': os.path.basename(filepath),
        'encoding': None,
        'confidence': 0,
        'bom': None,
        'valid_utf8': False
    }
    
    # Vérifier BOM
    if raw.startswith(b'\xef\xbb\xbf'):
        result['bom'] = 'UTF-8 BOM'
    elif raw.startswith(b'\xff\xfe'):
        result['bom'] = 'UTF-16 LE BOM'
    elif raw.startswith(b'\xfe\xff'):
        result['bom'] = 'UTF-16 BE BOM'
    else:
        result['bom'] = 'NO BOM'
    
    # Détecter encodage
    detection = chardet.detect(raw)
    result['encoding'] = detection['encoding']
    result['confidence'] = detection['confidence'] * 100
    
    # Vérifier si c'est du UTF-8 valide
    try:
        raw.decode('utf-8')
        result['valid_utf8'] = True
    except UnicodeDecodeError:
        result['valid_utf8'] = False
    
    return result


def main():
    directory = sys.argv[1] if len(sys.argv) > 1 else 'data/output'
    
    if not os.path.exists(directory):
        print(f"❌ Dossier introuvable: {directory}")
        sys.exit(1)
    
    print(f"\n{'='*80}")
    print(f"📋 VÉRIFICATION ENCODAGE: {directory}")
    print(f"{'='*80}\n")
    
    files = [f for f in os.listdir(directory) if f.endswith('.csv')]
    
    if not files:
        print("❌ Aucun fichier CSV trouvé")
        sys.exit(1)
    
    all_ok = True
    
    for filename in sorted(files):
        filepath = os.path.join(directory, filename)
        result = check_file_encoding(filepath)
        
        # Déterminer le statut
        is_utf8_no_bom = (
            result['valid_utf8'] and 
            result['bom'] == 'NO BOM' and
            result['encoding'] in ['utf-8', 'ascii']
        )
        
        status = "✅" if is_utf8_no_bom else "⚠️"
        
        if not is_utf8_no_bom:
            all_ok = False
        
        print(f"{status} {result['file']}")
        print(f"   Encodage: {result['encoding']} ({result['confidence']:.1f}% confiance)")
        print(f"   BOM: {result['bom']}")
        print(f"   UTF-8 valide: {'Oui' if result['valid_utf8'] else 'Non'}")
        print()
    
    print(f"{'='*80}")
    if all_ok:
        print("✅ TOUS LES FICHIERS: UTF-8 sans BOM ✨")
    else:
        print("⚠️  CERTAINS FICHIERS ont des problèmes d'encodage")
    print(f"{'='*80}\n")


if __name__ == '__main__':
    main()
