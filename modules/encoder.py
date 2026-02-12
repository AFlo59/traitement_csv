"""
Module de détection et conversion d'encodage
Fonction: Détecter l'encodage et convertir en UTF-8
"""

import os
import chardet
from typing import Dict, Tuple


def detect_encoding(filepath: str) -> Dict:
    """
    Détecte l'encodage d'un fichier
    
    Args:
        filepath: Chemin du fichier à analyser
        
    Returns:
        Dict avec l'encodage détecté et la confiance
    """
    result = {
        'encoding': None,
        'confidence': 0.0,
        'bom_detected': None
    }
    
    try:
        with open(filepath, 'rb') as f:
            raw_data = f.read()
        
        # Détecter BOM
        if raw_data.startswith(b'\xff\xfe') or raw_data.startswith(b'\xfe\xff'):
            result['encoding'] = 'utf-16'
            result['bom_detected'] = 'UTF-16'
            result['confidence'] = 1.0
        elif raw_data.startswith(b'\xef\xbb\xbf'):
            result['encoding'] = 'utf-8-sig'
            result['bom_detected'] = 'UTF-8'
            result['confidence'] = 1.0
        else:
            # Utiliser chardet
            detection = chardet.detect(raw_data[:10000])
            result['encoding'] = detection['encoding'] or 'utf-8'
            result['confidence'] = detection['confidence']
            result['bom_detected'] = None
        
        print(f"📝 Encodage détecté: {result['encoding']} (confiance: {result['confidence']:.2%})")
        
    except Exception as e:
        print(f"❌ Erreur détection encodage: {str(e)}")
        result['encoding'] = 'utf-8'  # Fallback
    
    return result


def convert_to_utf8(input_path: str, output_dir: str = "data/input") -> Dict:
    """
    Convertit un fichier en UTF-8
    
    Args:
        input_path: Chemin du fichier source
        output_dir: Dossier de destination
        
    Returns:
        Dict avec le statut de conversion
    """
    result = {
        'success': False,
        'input_path': input_path,
        'output_path': None,
        'original_encoding': None,
        'error': None
    }
    
    try:
        os.makedirs(output_dir, exist_ok=True)
        
        # Détecter l'encodage
        encoding_info = detect_encoding(input_path)
        result['original_encoding'] = encoding_info['encoding']
        
        # Lire avec l'encodage détecté
        with open(input_path, 'rb') as f:
            content = f.read()
        
        text = content.decode(result['original_encoding'], errors='replace')
        
        # Supprimer BOM UTF-8 si présent
        if text.startswith('\ufeff'):
            text = text[1:]
        
        # Sauvegarder en UTF-8 sans BOM
        filename = os.path.basename(input_path)
        output_path = os.path.join(output_dir, filename)
        
        with open(output_path, 'w', encoding='utf-8', newline='') as f:
            f.write(text)
        
        result['success'] = True
        result['output_path'] = output_path
        
        print(f"✅ Converti en UTF-8: {filename}")
        
    except Exception as e:
        result['error'] = str(e)
        print(f"❌ Erreur conversion: {str(e)}")
    
    return result


if __name__ == "__main__":
    # Test du module
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python -m modules.encoder <filepath>")
        sys.exit(1)
    
    filepath = sys.argv[1]
    
    # Détection
    encoding_info = detect_encoding(filepath)
    print(f"\nEncodage: {encoding_info}")
    
    # Conversion
    result = convert_to_utf8(filepath)
    print(f"\nConversion: {result}")
