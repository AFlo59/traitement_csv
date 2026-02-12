# Guide d'utilisation - Architecture Modulaire

## 🎯 Principe: Un Script = Une Fonction

Chaque script réalise **une seule tâche** et peut être utilisé indépendamment.

## 📁 Structure du Projet

```
traitement_csv/
├── modules/                    # Modules réutilisables
│   ├── downloader.py          # Téléchargement
│   ├── encoder.py             # Encodage
│   ├── delimiter_detector.py  # Détection délimiteur
│   ├── header_detector.py     # Détection en-tête
│   ├── cleaner.py             # Nettoyage
│   ├── validator.py           # Validation
│   ├── column_analyzer.py     # Analyse types
│   └── schema_generator.py    # Génération schéma BigQuery
│
├── Scripts individuels (un script = une tâche)
│   ├── download.py            # Télécharger un fichier
│   ├── convert_utf8.py        # Convertir en UTF-8
│   ├── detect_delimiter.py    # Détecter délimiteur
│   ├── detect_header.py       # Détecter en-tête
│   ├── clean.py               # Nettoyer CSV
│   ├── validate.py            # Valider CSV
│   ├── analyze_types.py       # Analyser types colonnes
│   ├── generate_schema.py     # Générer schéma BigQuery
│   └── analyze_csv.py         # Analyse complète
│
├── Pipelines (combinaison de modules)
│   ├── main.py                # Pipeline basique
│   └── pipeline_complete.py   # Pipeline complet avec schéma
│
└── data/
    ├── download/              # Fichiers bruts
    ├── input/                 # Fichiers UTF-8
    ├── output/                # Fichiers nettoyés
    └── schemas/               # Schémas BigQuery générés
```

## 🚀 Modes d'utilisation

### Mode 1: Pipeline Automatique Complet

**Tout en une seule commande:**

```bash
python pipeline_complete.py
```

Exécute automatiquement:
1. ✅ Téléchargement tous les CSV configurés
2. ✅ Conversion UTF-8
3. ✅ Détection délimiteur
4. ✅ Détection en-tête
5. ✅ Nettoyage
6. ✅ Validation
7. ✅ **Analyse types de données par colonne**
8. ✅ **Génération schéma BigQuery**

**Résultats:**
- CSV nettoyés: `data/output/`
- Schémas SQL: `data/schemas/*.sql`
- Schémas JSON: `data/schemas/*.json`
- Rapport: `data/report_*.txt`

---

### Mode 2: Scripts Individuels (Modulaire)

#### 1️⃣ Télécharger un fichier

```bash
python download.py <filename> <url>
```

**Exemple:**
```bash
python download.py DimProduct.csv https://raw.githubusercontent.com/.../DimProduct.csv
```

**Sortie:** `data/download/DimProduct.csv`

---

#### 2️⃣ Convertir en UTF-8

```bash
python convert_utf8.py <filepath>
```

**Exemple:**
```bash
python convert_utf8.py data/download/DimProduct.csv
```

**Sortie:** `data/input/DimProduct.csv`

---

#### 3️⃣ Détecter le délimiteur

```bash
python detect_delimiter.py <filepath>
```

**Exemple:**
```bash
python detect_delimiter.py data/input/DimProduct.csv
```

**Affiche:** Délimiteur détecté (`,`, `|`, `\t`, `;`)

---

#### 4️⃣ Détecter l'en-tête

```bash
python detect_header.py <filepath>
```

**Exemple:**
```bash
python detect_header.py data/input/DimProduct.csv
```

**Affiche:** Si première ligne = en-tête ou données

---

#### 5️⃣ Nettoyer le CSV

```bash
python clean.py <filepath> [delimiter]
```

**Exemples:**
```bash
# Auto-détection du délimiteur
python clean.py data/input/DimProduct.csv

# Spécifier le délimiteur
python clean.py data/input/DimProduct.csv "|"
```

**Sortie:** `data/output/DimProduct.csv`

---

#### 6️⃣ Valider le CSV

```bash
python validate.py <filepath> [delimiter]
```

**Exemple:**
```bash
python validate.py data/output/DimProduct.csv
```

**Affiche:** Erreurs de structure (colonnes manquantes, etc.)

---

#### 7️⃣ Analyser les types de colonnes

```bash
python analyze_types.py <filepath> [sample_size]
```

**Exemples:**
```bash
# Analyser 1000 lignes (défaut)
python analyze_types.py data/output/DimProduct.csv

# Analyser 5000 lignes
python analyze_types.py data/output/DimProduct.csv 5000

# Analyser tout le fichier
python analyze_types.py data/output/DimProduct.csv 0
```

**Affiche:**
- Type détecté pour chaque colonne (INT64, FLOAT64, STRING, DATE, etc.)
- Distribution des types dans chaque colonne
- Pourcentage de NULL

---

#### 8️⃣ Générer schéma BigQuery

```bash
python generate_schema.py <filepath> <table_name>
```

**Exemple:**
```bash
python generate_schema.py data/output/DimProduct.csv dim_product
```

**Sortie:**
- `data/schemas/dim_product_schema.sql` - SQL complet
- `data/schemas/dim_product_schema.json` - Schéma JSON

**Le SQL contient:**
1. Table de staging avec types appropriés
2. Table externe (tout en STRING)
3. INSERT avec conversion de types

---

#### 9️⃣ Analyse complète d'un fichier

```bash
python analyze_csv.py <filepath>
```

**Affiche:** Rapport détaillé (encodage, délimiteur, structure, problèmes)

---

### Mode 3: Utilisation en Python

**Importer et utiliser les modules:**

```python
from modules import *

# Pipeline personnalisé
url = "https://example.com/data.csv"

# 1. Télécharger
dl = download_file("data.csv", url)

# 2. Convertir UTF-8
enc = convert_to_utf8(dl['output_path'])

# 3. Détecter délimiteur
delim = detect_delimiter(enc['output_path'])

# 4. Détecter en-tête
header = detect_header(enc['output_path'], delimiter=delim['delimiter'])

# 5. Nettoyer
clean = clean_csv(enc['output_path'], delimiter=delim['delimiter'])

# 6. Analyser colonnes
analysis = analyze_columns(
    clean['output_path'],
    delimiter=delim['delimiter'],
    has_header=header['has_header']
)

# 7. Générer schéma
analysis['delimiter'] = delim['delimiter']
schema = generate_bigquery_schema(analysis, table_name='my_table')
save_schema(schema)
```

---

## 📊 Analyse de Types - Hiérarchie

Le module `column_analyzer.py` utilise une **hiérarchie de types intelligente**:

```
NULL < BOOLEAN < INTEGER < FLOAT < DATE < DATETIME < TIMESTAMP < STRING
```

**Stratégie de détection:**
1. Analyser chaque valeur de la colonne
2. Détecter le type de chaque valeur
3. Si un type représente > 80% → type dominant
4. Sinon, prendre le type le plus fréquent (> 10%)
5. En dernier recours: STRING

**Exemple:**

```
Colonne "price":
- 850 valeurs: FLOAT (42.99, 15.50, etc.)
- 100 valeurs: INTEGER (10, 20, etc.)
- 50 valeurs: NULL
→ Type dominant: FLOAT64 (85% des valeurs non-NULL)
```

---

## 🏗️ Schéma BigQuery Généré

Le schéma généré contient **3 parties**:

### 1. Table de staging (types appropriés)

```sql
CREATE OR REPLACE TABLE staging.stg_dim_product (
    ProductKey       INT64,
    ProductName      STRING,
    StandardCost     FLOAT64,
    ListPrice        FLOAT64,
    StartDate        DATE,
    _ingested_at     TIMESTAMP,
    _source_file     STRING
);
```

### 2. Table externe (tout en STRING)

```sql
CREATE OR REPLACE EXTERNAL TABLE staging.ext_dim_product (
    ProductKey       STRING,
    ProductName      STRING,
    StandardCost     STRING,
    -- ...
)
OPTIONS (
    format = 'CSV',
    uris = ['gs://your-bucket/landing/dim_product.csv'],
    field_delimiter = ',',
    skip_leading_rows = 1,
    quote = '"',
    allow_quoted_newlines = TRUE
);
```

### 3. INSERT avec conversion

```sql
INSERT INTO staging.stg_dim_product
SELECT
    SAFE_CAST(ProductKey AS INT64) AS ProductKey,
    ProductName,
    SAFE_CAST(StandardCost AS FLOAT64) AS StandardCost,
    SAFE.PARSE_DATE('%Y-%m-%d', StartDate) AS StartDate,
    CURRENT_TIMESTAMP() AS _ingested_at,
    'dim_product.csv' AS _source_file
FROM staging.ext_dim_product;
```

---

## 🔧 Configuration

Modifiez [config.py](config.py):

```python
FILES = {
    "MonFichier.csv": "https://url-du-fichier.csv",
    # Ajouter d'autres fichiers ici
}

PROCESSING_CONFIG = {
    "max_workers": 3,      # Parallélisme
    "timeout": 60,         # Timeout téléchargement
}
```

---

## 💡 Cas d'usage pratiques

### Problème: DimProduct.csv ne se charge pas dans BigQuery

**Solution étape par étape:**

```bash
# 1. Analyser le problème
python analyze_csv.py data/DimProduct.csv

# 2. Télécharger et nettoyer
python download.py DimProduct.csv <url>
python convert_utf8.py data/download/DimProduct.csv
python clean.py data/input/DimProduct.csv

# 3. Analyser les types
python analyze_types.py data/output/DimProduct.csv

# 4. Générer le schéma adapté
python generate_schema.py data/output/DimProduct.csv dim_product

# 5. Utiliser le SQL généré
# Ouvrir data/schemas/dim_product_schema.sql
```

### Créer un pipeline custom

```python
# custom_pipeline.py
from modules import *

# Traiter seulement les fichiers problématiques
problem_files = ['DimProduct.csv', 'DimDate.csv']

for filename in problem_files:
    # Télécharger
    dl = download_file(filename, FILES[filename])
    
    # Conversion et nettoyage
    enc = convert_to_utf8(dl['output_path'])
    delim = detect_delimiter(enc['output_path'])
    clean = clean_csv(enc['output_path'], delimiter=delim['delimiter'])
    
    # Analyse et schéma
    header = detect_header(clean['output_path'], delimiter=delim['delimiter'])
    analysis = analyze_columns(
        clean['output_path'],
        delimiter=delim['delimiter'],
        has_header=header['has_header']
    )
    
    # Générer schéma
    analysis['delimiter'] = delim['delimiter']
    table_name = filename.replace('.csv', '').lower()
    schema = generate_bigquery_schema(analysis, table_name)
    save_schema(schema)
```

---

## 🎯 Résumé des Commandes

| Tâche | Commande |
|-------|----------|
| Pipeline complet | `python pipeline_complete.py` |
| Télécharger | `python download.py <file> <url>` |
| Convertir UTF-8 | `python convert_utf8.py <file>` |
| Détecter délimiteur | `python detect_delimiter.py <file>` |
| Détecter en-tête | `python detect_header.py <file>` |
| Nettoyer | `python clean.py <file>` |
| Valider | `python validate.py <file>` |
| Analyser types | `python analyze_types.py <file>` |
| Générer schéma | `python generate_schema.py <file> <table>` |
| Analyser complet | `python analyze_csv.py <file>` |

---

## 📖 Documentation des Modules

Chaque module est documenté et testable:

```bash
# Tester un module individuellement
python -m modules.downloader test.csv https://example.com/data.csv
python -m modules.delimiter_detector data/test.csv
python -m modules.column_analyzer data/test.csv
```
