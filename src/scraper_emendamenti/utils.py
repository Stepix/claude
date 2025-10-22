"""
Utility functions per lo scraper
"""

import json
import logging
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import List, Dict


def setup_logging(output_dir: Path, level: int = logging.INFO) -> logging.Logger:
    """
    Configura il logging per lo scraper

    Args:
        output_dir: Directory per i file di log
        level: Livello di logging

    Returns:
        Logger configurato
    """
    log_dir = output_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    log_file = log_dir / f"scraper_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

    # Configura il logger root
    logging.basicConfig(
        level=level,
        format='%(asctime)s [%(levelname)8s] %(name)s: %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

    logger = logging.getLogger(__name__)
    logger.info(f"Logging configurato. File: {log_file}")

    return logger


def save_results(
    emendamenti: List[Dict],
    output_dir: Path,
    prefix: str = "emendamenti",
    save_csv: bool = True,
    save_json: bool = True,
    save_excel: bool = False
):
    """
    Salva i risultati in vari formati

    Args:
        emendamenti: Lista di emendamenti estratti
        output_dir: Directory di output
        prefix: Prefisso per i nomi dei file
        save_csv: Se True, salva in formato CSV
        save_json: Se True, salva in formato JSON
        save_excel: Se True, salva in formato Excel
    """
    if not emendamenti:
        logging.warning("Nessun emendamento da salvare")
        return

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    df = pd.DataFrame(emendamenti)

    saved_files = []

    # CSV
    if save_csv:
        csv_filename = output_dir / f"{prefix}_{timestamp}.csv"
        df.to_csv(csv_filename, index=False, encoding='utf-8-sig')
        saved_files.append(csv_filename)
        logging.info(f"CSV salvato: {csv_filename}")

    # JSON
    if save_json:
        json_filename = output_dir / f"{prefix}_{timestamp}.json"
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(emendamenti, f, ensure_ascii=False, indent=2)
        saved_files.append(json_filename)
        logging.info(f"JSON salvato: {json_filename}")

    # Excel
    if save_excel:
        try:
            excel_filename = output_dir / f"{prefix}_{timestamp}.xlsx"
            df.to_excel(excel_filename, index=False, engine='openpyxl')
            saved_files.append(excel_filename)
            logging.info(f"Excel salvato: {excel_filename}")
        except Exception as e:
            logging.warning(f"Errore salvando Excel: {e}")

    # Statistiche
    print_statistics(emendamenti)

    return saved_files


def print_statistics(emendamenti: List[Dict]):
    """
    Stampa statistiche sui risultati

    Args:
        emendamenti: Lista di emendamenti estratti
    """
    logger = logging.getLogger(__name__)

    if not emendamenti:
        logger.warning("Nessun emendamento per statistiche")
        return

    total = len(emendamenti)
    errori = sum(1 for em in emendamenti if 'Errore' in em.get('testo', ''))
    validi = total - errori

    # Estrai metadati dal primo emendamento
    first = emendamenti[0]

    logger.info(f"\n{'='*60}")
    logger.info("STATISTICHE FINALI:")
    logger.info(f"Legislatura: {first.get('legislatura', 'N/A')}")
    logger.info(f"Numero atto: {first.get('numero_atto', 'N/A')}")
    logger.info(f"Commissione: {first.get('commissione', 'N/A')}")
    logger.info(f"Data seduta: {first.get('data_seduta', 'N/A')}")
    logger.info(f"Totale emendamenti: {total}")
    logger.info(f"Con errori: {errori}")
    logger.info(f"Validi: {validi}")

    # Statistiche presentatori
    presentatori_count = {}
    for em in emendamenti:
        pres = em.get('presentatori', '').strip()
        if pres and 'Errore' not in em.get('testo', ''):
            presentatori_count[pres] = presentatori_count.get(pres, 0) + 1

    if presentatori_count:
        logger.info(f"\nTop 10 presentatori:")
        for pres, count in sorted(presentatori_count.items(), key=lambda x: x[1], reverse=True)[:10]:
            logger.info(f"  {pres}: {count} emendamenti")

    logger.info(f"{'='*60}\n")


def load_config_from_file(config_file: Path) -> Dict:
    """
    Carica configurazione da file JSON

    Args:
        config_file: Path al file di configurazione

    Returns:
        Dizionario con la configurazione
    """
    with open(config_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def analyze_emendamenti(emendamenti: List[Dict]) -> pd.DataFrame:
    """
    Crea un DataFrame pandas con analisi degli emendamenti

    Args:
        emendamenti: Lista di emendamenti estratti

    Returns:
        DataFrame pandas con analisi
    """
    df = pd.DataFrame(emendamenti)

    if df.empty:
        return df

    # Aggiungi colonne calcolate
    df['lunghezza_testo'] = df['testo'].str.len()
    df['ha_errore'] = df['testo'].str.contains('Errore', na=False)
    df['numero_presentatori'] = df['presentatori'].str.split(',').str.len()

    # Converti data estrazione in datetime
    if 'data_estrazione' in df.columns:
        df['data_estrazione'] = pd.to_datetime(df['data_estrazione'])

    return df


def export_summary(emendamenti: List[Dict], output_file: Path):
    """
    Esporta un riassunto testuale degli emendamenti

    Args:
        emendamenti: Lista di emendamenti estratti
        output_file: File di output
    """
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("RIASSUNTO EMENDAMENTI\n")
        f.write("=" * 80 + "\n\n")

        for em in emendamenti:
            f.write(f"ID: {em['id']}\n")
            f.write(f"Presentatori: {em.get('presentatori', 'N/A')}\n")
            f.write(f"Articolo: {em.get('articolo', 'N/A')}\n")
            f.write(f"Tipo: {em.get('tipo', 'N/A')}\n")
            f.write(f"Stato: {em.get('stato', 'N/A')}\n")
            f.write(f"Testo:\n{em.get('testo', 'N/A')[:500]}...\n")
            f.write(f"URL: {em['url']}\n")
            f.write("-" * 80 + "\n\n")

    logging.info(f"Riassunto esportato: {output_file}")
