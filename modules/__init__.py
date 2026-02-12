"""
Modules de traitement CSV pour BigQuery
Architecture modulaire: un script = une fonction
"""

from .downloader import download_file
from .encoder import detect_encoding, convert_to_utf8
from .delimiter_detector import detect_delimiter
from .header_detector import detect_header
from .cleaner import clean_csv
from .validator import validate_csv
from .column_analyzer import analyze_columns, DataTypeDetector
from .schema_generator import generate_bigquery_schema, save_schema
from .reporter import generate_report

__all__ = [
    'download_file',
    'detect_encoding',
    'convert_to_utf8',
    'detect_delimiter',
    'detect_header',
    'clean_csv',
    'validate_csv',
    'analyze_columns',
    'DataTypeDetector',
    'generate_bigquery_schema',
    'save_schema',
    'generate_report'
]
