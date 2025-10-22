"""
Esempi di utilizzo dello scraper emendamenti
"""

import sys
from pathlib import Path

# Aggiungi src al path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from scraper_emendamenti import EmendamentiScraper, ScraperConfig, URLParser
from scraper_emendamenti.utils import setup_logging, save_results
from scraper_emendamenti.config import DEBUG_CONFIG, NOTEBOOK_CONFIG


# =============================================================================
# ESEMPIO 1: Uso Base
# =============================================================================

def esempio_base():
    """Esempio di uso base dello scraper"""
    print("=" * 80)
    print("ESEMPIO 1: USO BASE")
    print("=" * 80)

    # URL della pagina
    url = "https://documenti.camera.it/apps/emendamenti/getProposteEmendativeSeduta.aspx?contenitorePortante=leg.19.eme.ac.2308&tipoSeduta=1&sedeEsame=referente&urnTestoRiferimento=urn:leg:19:2308:null:null:com:0111:referente&dataSeduta=20250331&tipoListaEmendamenti=1"

    # Crea scraper con configurazione default
    scraper = EmendamentiScraper(url=url)

    # Estrai tutti gli emendamenti
    emendamenti = scraper.extract_all()

    # Salva risultati
    save_results(
        emendamenti,
        output_dir=Path("output"),
        prefix=scraper.url_parser.get_output_prefix()
    )

    print(f"\n Estratti {len(emendamenti)} emendamenti")


# =============================================================================
# ESEMPIO 2: Configurazione Personalizzata
# =============================================================================

def esempio_configurazione_personalizzata():
    """Esempio con configurazione personalizzata"""
    print("\n" + "=" * 80)
    print("ESEMPIO 2: CONFIGURAZIONE PERSONALIZZATA")
    print("=" * 80)

    url = "https://documenti.camera.it/apps/emendamenti/..."

    # Crea configurazione custom
    config = ScraperConfig(
        max_workers=2,          # Solo 2 thread
        headless=False,         # Browser visibile
        save_html_pages=True,   # Salva HTML per debug
        backup_interval=5,      # Backup ogni 5 emendamenti
        output_dir=Path("output_custom")
    )

    # Setup logging
    logger = setup_logging(config.output_dir)

    # Crea scraper
    scraper = EmendamentiScraper(url=url, config=config)

    # Estrai
    emendamenti = scraper.extract_all()

    print(f"\n Estratti {len(emendamenti)} emendamenti in modalità debug")


# =============================================================================
# ESEMPIO 3: Estrazione Solo ID
# =============================================================================

def esempio_solo_ids():
    """Esempio: estrai solo la lista degli ID"""
    print("\n" + "=" * 80)
    print("ESEMPIO 3: ESTRAZIONE SOLO ID")
    print("=" * 80)

    url = "https://documenti.camera.it/apps/emendamenti/..."

    scraper = EmendamentiScraper(url=url)

    # Estrai solo gli ID
    ids = scraper.extract_ids()

    print(f"\nTrovati {len(ids)} emendamenti:")
    for i, em_id in enumerate(ids[:10], 1):
        print(f"  {i}. {em_id}")

    if len(ids) > 10:
        print(f"  ... e altri {len(ids) - 10}")


# =============================================================================
# ESEMPIO 4: Estrazione Batch Specifica
# =============================================================================

def esempio_batch_specifico():
    """Esempio: estrai solo alcuni emendamenti specifici"""
    print("\n" + "=" * 80)
    print("ESEMPIO 4: ESTRAZIONE BATCH SPECIFICO")
    print("=" * 80)

    url = "https://documenti.camera.it/apps/emendamenti/..."

    scraper = EmendamentiScraper(url=url)

    # Definisci gli ID che vuoi estrarre
    ids_target = ["1.1", "1.2", "2.1", "2.2", "3.1"]

    print(f"Estrazione di {len(ids_target)} emendamenti specifici...")

    # Usa l'extractor direttamente
    emendamenti = scraper.extractor.extract_batch(ids_target)

    for em in emendamenti:
        print(f"  - {em['id']}: {em['presentatori']}")


# =============================================================================
# ESEMPIO 5: Parsing URL e Metadati
# =============================================================================

def esempio_parsing_url():
    """Esempio: parsing URL per estrarre metadati"""
    print("\n" + "=" * 80)
    print("ESEMPIO 5: PARSING URL E METADATI")
    print("=" * 80)

    url = "https://documenti.camera.it/apps/emendamenti/getProposteEmendativeSeduta.aspx?contenitorePortante=leg.19.eme.ac.2308&tipoSeduta=1&sedeEsame=referente&urnTestoRiferimento=urn:leg:19:2308:null:null:com:0111:referente&dataSeduta=20250331&tipoListaEmendamenti=1"

    # Usa solo il parser
    parser = URLParser(url)

    # Estrai metadati
    metadata = parser.get_metadata()

    print("\nMetadati estratti:")
    for key, value in metadata.items():
        print(f"  {key}: {value}")

    # Costruisci URL per emendamento specifico
    print("\nURL emendamento 1.1:")
    print(parser.build_emendamento_url("1.1"))


# =============================================================================
# ESEMPIO 6: Gestione Errori e Retry
# =============================================================================

def esempio_gestione_errori():
    """Esempio: gestione errori con retry"""
    print("\n" + "=" * 80)
    print("ESEMPIO 6: GESTIONE ERRORI E RETRY")
    print("=" * 80)

    url = "https://documenti.camera.it/apps/emendamenti/..."

    # Configurazione con più retry
    config = ScraperConfig(
        retry_attempts=5,       # Più tentativi
        page_load_timeout=30,   # Timeout più breve
        wait_after_load=5       # Attesa ridotta
    )

    scraper = EmendamentiScraper(url=url, config=config)

    try:
        emendamenti = scraper.extract_all()

        # Conta errori
        errori = sum(1 for em in emendamenti if 'Errore' in em['testo'])
        validi = len(emendamenti) - errori

        print(f"\nRisultati:")
        print(f"  Totale: {len(emendamenti)}")
        print(f"  Validi: {validi}")
        print(f"  Errori: {errori}")

    except Exception as e:
        print(f"\n Errore: {e}")


# =============================================================================
# ESEMPIO 7: Configurazione da File JSON
# =============================================================================

def esempio_config_da_file():
    """Esempio: carica configurazione da file"""
    print("\n" + "=" * 80)
    print("ESEMPIO 7: CONFIGURAZIONE DA FILE JSON")
    print("=" * 80)

    import json

    # Carica config da file
    config_file = Path(__file__).parent.parent / "config" / "config_example.json"

    with open(config_file, 'r') as f:
        config_dict = json.load(f)

    config = ScraperConfig.from_dict(config_dict)

    print("Configurazione caricata:")
    print(json.dumps(config.to_dict(), indent=2))


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("ESEMPI DI UTILIZZO SCRAPER EMENDAMENTI")
    print("=" * 80)

    # Scegli quale esempio eseguire
    print("\nEsempi disponibili:")
    print("1. Uso base")
    print("2. Configurazione personalizzata")
    print("3. Estrazione solo ID")
    print("4. Batch specifico")
    print("5. Parsing URL")
    print("6. Gestione errori")
    print("7. Config da file")

    scelta = input("\nScegli un esempio (1-7, o 'all' per tutti): ").strip()

    if scelta == "1":
        esempio_base()
    elif scelta == "2":
        esempio_configurazione_personalizzata()
    elif scelta == "3":
        esempio_solo_ids()
    elif scelta == "4":
        esempio_batch_specifico()
    elif scelta == "5":
        esempio_parsing_url()
    elif scelta == "6":
        esempio_gestione_errori()
    elif scelta == "7":
        esempio_config_da_file()
    elif scelta.lower() == "all":
        esempio_parsing_url()  # Questo è quello più sicuro
        esempio_config_da_file()
        print("\nNOTA: Gli altri esempi richiedono un URL valido e Chrome installato")
    else:
        print("Scelta non valida")
