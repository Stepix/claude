"""
Command Line Interface per lo scraper emendamenti
"""

import argparse
import sys
import json
from pathlib import Path
import logging

from .scraper import EmendamentiScraper
from .config import ScraperConfig, PRODUCTION_CONFIG, DEBUG_CONFIG
from .utils import setup_logging, save_results


def main():
    """Entry point per CLI"""
    parser = argparse.ArgumentParser(
        description="Scraper per emendamenti della Camera dei Deputati",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Esempi d'uso:

  # Scraping base con URL
  scraper-emendamenti --url "https://documenti.camera.it/apps/emendamenti/..."

  # Con configurazione personalizzata
  scraper-emendamenti --url "..." --config config.json

  # Debug mode (visibile, verbose)
  scraper-emendamenti --url "..." --debug

  # Output in directory specifica
  scraper-emendamenti --url "..." --output ./miei_dati

  # Con più thread
  scraper-emendamenti --url "..." --workers 8

Per maggiori informazioni: https://github.com/yourusername/scraper-emendamenti
        """
    )

    # Argomenti richiesti
    parser.add_argument(
        "--url",
        required=True,
        help="URL della pagina con lista emendamenti"
    )

    # Output
    parser.add_argument(
        "--output", "-o",
        default="output",
        help="Directory di output (default: output)"
    )

    # Configurazione
    parser.add_argument(
        "--config", "-c",
        type=Path,
        help="File di configurazione JSON"
    )

    # Performance
    parser.add_argument(
        "--workers", "-w",
        type=int,
        help="Numero di thread paralleli"
    )

    # Modalità
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Modalità debug (browser visibile, verbose)"
    )

    parser.add_argument(
        "--no-backup",
        action="store_true",
        help="Disabilita salvataggio automatico backup"
    )

    # Formati output
    parser.add_argument(
        "--no-csv",
        action="store_true",
        help="Non salvare CSV"
    )

    parser.add_argument(
        "--no-json",
        action="store_true",
        help="Non salvare JSON"
    )

    parser.add_argument(
        "--excel",
        action="store_true",
        help="Salva anche in formato Excel"
    )

    # Logging
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Output verbose"
    )

    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Solo errori"
    )

    # Version
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 1.0.0"
    )

    args = parser.parse_args()

    # Configura logging
    log_level = logging.WARNING if args.quiet else (logging.DEBUG if args.verbose else logging.INFO)
    output_dir = Path(args.output)
    logger = setup_logging(output_dir, level=log_level)

    # Carica configurazione
    if args.config:
        logger.info(f"Caricamento configurazione da {args.config}")
        try:
            with open(args.config, 'r', encoding='utf-8') as f:
                config_dict = json.load(f)
            config = ScraperConfig.from_dict(config_dict)
        except Exception as e:
            logger.error(f"Errore caricando configurazione: {e}")
            return 1
    elif args.debug:
        logger.info("Modalità DEBUG attivata")
        config = DEBUG_CONFIG
    else:
        config = PRODUCTION_CONFIG

    # Override configurazione con argomenti CLI
    if args.workers:
        config.max_workers = args.workers

    config.output_dir = output_dir

    if args.no_backup:
        config.save_backup = False

    # Mostra configurazione
    logger.info("Configurazione:")
    logger.info(f"  URL: {args.url}")
    logger.info(f"  Output: {output_dir}")
    logger.info(f"  Workers: {config.max_workers}")
    logger.info(f"  Headless: {config.headless}")
    logger.info(f"  Backup: {config.save_backup}")

    # Crea scraper
    try:
        logger.info("Inizializzazione scraper...")
        scraper = EmendamentiScraper(url=args.url, config=config)

        # Esegui scraping
        logger.info("Avvio estrazione emendamenti...")
        emendamenti = scraper.extract_all()

        if not emendamenti:
            logger.error("Nessun emendamento estratto!")
            return 1

        # Salva risultati
        logger.info("Salvataggio risultati...")
        prefix = scraper.url_parser.get_output_prefix()

        save_results(
            emendamenti,
            output_dir=output_dir,
            prefix=prefix,
            save_csv=not args.no_csv,
            save_json=not args.no_json,
            save_excel=args.excel
        )

        logger.info(" Completato con successo!")
        return 0

    except KeyboardInterrupt:
        logger.warning("\nInterruzione da utente")
        return 130

    except Exception as e:
        logger.error(f"Errore critico: {e}", exc_info=args.verbose or args.debug)
        return 1


if __name__ == "__main__":
    sys.exit(main())
