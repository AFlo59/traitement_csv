# 📋 Structure du Projet - Récapitulatif

## ✨ Organisation Propre

```
traitement_csv/
│
├── 🎯 RACINE (fichiers principaux uniquement)
│   ├── main.py              ⭐ POINT D'ENTRÉE UNIQUE
│   ├── config.py            ⚙️  Configuration des URLs
│   ├── requirements.txt     📦 Dépendances
│   ├── README.md            📖 Documentation principale
│   ├── GUIDE.md             📚 Guide complet
│   └── wsl_help.sh          🐧 Aide pour WSL/Linux
│
├── 📁 modules/              (Code réutilisable)
│   ├── __init__.py
│   ├── downloader.py        - Téléchargement
│   ├── encoder.py           - Encodage UTF-8
│   ├── delimiter_detector.py- Détection délimiteur
│   ├── header_detector.py   - Détection en-tête
│   ├── cleaner.py           - Nettoyage CSV
│   ├── validator.py         - Validation
│   ├── column_analyzer.py   - Analyse types
│   ├── schema_generator.py  - Génération schéma
│   └── reporter.py          - Rapports
│
├── 📁 scripts/              (Scripts individuels)
│   ├── download.py          - Télécharger un fichier
│   ├── convert_utf8.py      - Convertir UTF-8
│   ├── detect_delimiter.py  - Détecter délimiteur
│   ├── detect_header.py     - Détecter en-tête
│   ├── clean.py             - Nettoyer CSV
│   ├── validate.py          - Valider CSV
│   ├── analyze_types.py     - Analyser types colonnes
│   ├── generate_schema.py   - Générer schéma BigQuery
│   ├── analyze_csv.py       - Analyse complète
│   ├── pipeline_complete.py - Pipeline alternatif
│   └── test_modules.py      - Tests
│
└── 📁 data/                 (Données générées)
    ├── download/            - Fichiers bruts téléchargés
    ├── input/               - Fichiers UTF-8 convertis
    ├── output/              - Fichiers nettoyés (pour BigQuery)
    └── schemas/             - Schémas SQL générés
```

## 🚀 Commandes Principales

### Windows (PowerShell)

```powershell
# Installation
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Exécution principale
python main.py

# Mode automatique
python main.py --auto

# Scripts individuels
python scripts/analyze_types.py data/output/fichier.csv
python scripts/generate_schema.py data/output/fichier.csv nom_table
```

### Linux/Mac/WSL

```bash
# Installation
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Exécution principale
python main.py

# Mode automatique
python main.py --auto

# Scripts individuels
python scripts/analyze_types.py data/output/fichier.csv
python scripts/generate_schema.py data/output/fichier.csv nom_table
```

## 🎯 Workflow Type

```bash
# 1. Activer l'environnement
source venv/bin/activate    # WSL/Linux
.\venv\Scripts\Activate.ps1 # Windows

# 2. Éditer la configuration
nano config.py              # Ajouter vos URLs

# 3. Lancer le pipeline complet
python main.py --auto

# 4. Résultats disponibles dans:
ls data/output/             # CSV nettoyés
ls data/schemas/            # Schémas SQL BigQuery

# 5. Upload vers GCS
gsutil -m cp data/output/*.csv gs://votre-bucket/landing/

# 6. Exécuter les schémas dans BigQuery
# Ouvrir data/schemas/*.sql
```

## 🎨 Avantages de cette Organisation

✅ **Un seul point d'entrée**: `main.py` à la racine
✅ **Tout est rangé**: modules/ et scripts/ séparés
✅ **Facile à naviguer**: structure claire
✅ **Modulaire**: chaque fichier = une fonction
✅ **Réutilisable**: modules importables partout
✅ **Évolutif**: facile d'ajouter de nouveaux scripts

## 📝 Notes

- **main.py**: Utiliser pour 99% des cas
- **scripts/**: Pour tâches spécifiques ponctuelles
- **modules/**: Ne jamais modifier (sauf extension)
- **config.py**: Seul fichier à éditer régulièrement
- **data/**: Généré automatiquement

## 🔧 Personnalisation

Pour ajouter un nouveau CSV:

```python
# Éditer config.py
FILES = {
    "MonNouveau.csv": "https://url-du-fichier.csv",
    # ... autres fichiers
}
```

Puis:
```bash
python main.py --auto
```

## ❓ Aide

```bash
python main.py --help
cat GUIDE.md
bash wsl_help.sh  # Pour WSL
```
