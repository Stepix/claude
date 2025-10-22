"""
Scraper Emendamenti Camera dei Deputati
========================================

Package per lo scraping e l'analisi degli emendamenti della Camera dei Deputati.

Uso base:
    from scraper_emendamenti import EmendamentiScraper

    scraper = EmendamentiScraper(url="https://...")
    emendamenti = scraper.extract_all()

Uso avanzato:
    from scraper_emendamenti import URLParser, EmendamentoExtractor

    parser = URLParser(url)
    extractor = EmendamentoExtractor(parser)
    risultati = extractor.extract_batch(ids_list)
"""

__version__ = "1.0.0"
__author__ = "Claude"

from .parser import URLParser
from .scraper import EmendamentiScraper, EmendamentoExtractor
from .config import ScraperConfig
from .utils import setup_logging, save_results

__all__ = [
    'URLParser',
    'EmendamentiScraper',
    'EmendamentoExtractor',
    'ScraperConfig',
    'setup_logging',
    'save_results'
]
