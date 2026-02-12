"""
Module de téléchargement de fichiers
Fonction: Télécharger des fichiers depuis une URL
"""

import os
import requests
from typing import Dict


def download_file(filename: str, url: str, output_dir: str = "data/download", timeout: int = 60) -> Dict:
    """
    Télécharge un fichier depuis une URL
    
    Args:
        filename: Nom du fichier de sortie
        url: URL du fichier à télécharger
        output_dir: Dossier de destination
        timeout: Timeout en secondes
        
    Returns:
        Dict avec le statut et le chemin du fichier
    """
    result = {
        'success': False,
        'filename': filename,
        'output_path': None,
        'size_bytes': 0,
        'error': None
    }
    
    try:
        os.makedirs(output_dir, exist_ok=True)
        
        print(f"📥 Téléchargement: {filename}")
        
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        
        output_path = os.path.join(output_dir, filename)
        
        with open(output_path, 'wb') as f:
            f.write(response.content)
        
        result['success'] = True
        result['output_path'] = output_path
        result['size_bytes'] = len(response.content)
        
        print(f"✅ Téléchargé: {filename} ({result['size_bytes']:,} bytes)")
        
    except Exception as e:
        result['error'] = str(e)
        print(f"❌ Erreur téléchargement {filename}: {str(e)}")
    
    return result


if __name__ == "__main__":
    # Test du module
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python -m modules.downloader <filename> <url>")
        sys.exit(1)
    
    filename = sys.argv[1]
    url = sys.argv[2]
    
    result = download_file(filename, url)
    print(f"\nRésultat: {result}")
