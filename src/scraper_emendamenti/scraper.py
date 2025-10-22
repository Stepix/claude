"""
Scraper principale per emendamenti
"""

import time
import json
import logging
import threading
import concurrent.futures
from typing import List, Dict, Optional, Set
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By

from .config import ScraperConfig
from .parser import URLParser, EmendamentoParser

logger = logging.getLogger(__name__)


class ChromeDriver:
    """Gestione driver Chrome"""

    def __init__(self, config: ScraperConfig, use_page_load_timeout: bool = False):
        """
        Inizializza il driver Chrome

        Args:
            config: Configurazione dello scraper
            use_page_load_timeout: Se True, imposta timeout caricamento pagina
        """
        self.config = config
        self.use_page_load_timeout = use_page_load_timeout

    def create(self) -> webdriver.Chrome:
        """Crea e configura un driver Chrome"""
        options = Options()

        if self.config.headless:
            options.add_argument("--headless")

        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-notifications")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-logging")
        options.add_argument("--disable-web-security")
        options.add_argument("--ignore-certificate-errors")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        # Imposta preferenze
        prefs = {
            "profile.default_content_setting_values.notifications": 2
        }

        if self.config.disable_images:
            prefs["profile.managed_default_content_settings.images"] = 2

        options.add_experimental_option("prefs", prefs)
        options.add_argument(f'user-agent={self.config.user_agent}')

        driver = webdriver.Chrome(options=options)

        if self.use_page_load_timeout:
            driver.set_page_load_timeout(self.config.page_load_timeout)

        return driver


class EmendamentoExtractor:
    """Estrattore per singoli emendamenti"""

    def __init__(self, url_parser: URLParser, config: ScraperConfig):
        """
        Inizializza l'estrattore

        Args:
            url_parser: Parser URL configurato
            config: Configurazione dello scraper
        """
        self.url_parser = url_parser
        self.config = config
        self.metadata = url_parser.get_metadata()

    def extract_single(self, emendamento_id: str, retry_count: int = 0) -> Dict:
        """
        Estrae i dettagli di un singolo emendamento

        Args:
            emendamento_id: ID dell'emendamento
            retry_count: Numero di tentativi già effettuati

        Returns:
            Dizionario con i dati estratti
        """
        emendamento_url = self.url_parser.build_emendamento_url(emendamento_id)
        driver_factory = ChromeDriver(self.config, use_page_load_timeout=True)
        driver = driver_factory.create()

        try:
            logger.info(f"Caricamento emendamento {emendamento_id}")

            try:
                driver.get(emendamento_url)
            except Exception as e:
                logger.warning(f"Timeout su emendamento {emendamento_id}: {e}")
                try:
                    driver.execute_script("window.stop();")
                except:
                    pass

            time.sleep(2)

            # Salva HTML per debug
            if self.config.save_html_pages:
                html_filename = self.config.output_dir / "html" / f"emendamento_{emendamento_id.replace('.', '_')}.html"
                with open(html_filename, "w", encoding="utf-8") as f:
                    f.write(driver.page_source)

            # Estrai dati
            result = EmendamentoParser.extract_from_html(
                driver.page_source,
                emendamento_id,
                emendamento_url,
                self.metadata
            )

            logger.info(f" Emendamento {emendamento_id} estratto")
            return result

        except Exception as e:
            logger.error(f" Errore su emendamento {emendamento_id}: {e}")

            # Retry logic
            if retry_count < self.config.retry_attempts:
                logger.info(f"Tentativo {retry_count + 1}/{self.config.retry_attempts}")
                time.sleep(2 ** retry_count)
                return self.extract_single(emendamento_id, retry_count + 1)

            from datetime import datetime
            return {
                'id': emendamento_id,
                'presentatori': '',
                'articolo': '',
                'tipo': '',
                'stato': '',
                'testo': f'Errore dopo {self.config.retry_attempts} tentativi: {str(e)}',
                'url': emendamento_url,
                'data_estrazione': datetime.now().isoformat(),
                **self.metadata
            }

        finally:
            driver.quit()

    def extract_batch(self, emendamento_ids: List[str]) -> List[Dict]:
        """
        Estrae un batch di emendamenti in parallelo

        Args:
            emendamento_ids: Lista di ID emendamenti

        Returns:
            Lista di dizionari con i dati estratti
        """
        results = []

        with concurrent.futures.ThreadPoolExecutor(max_workers=self.config.max_workers) as executor:
            futures = [executor.submit(self.extract_single, em_id) for em_id in emendamento_ids]

            for future in concurrent.futures.as_completed(futures):
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    logger.error(f"Errore durante estrazione batch: {e}")

        return results


class EmendamentiScraper:
    """Scraper completo per emendamenti"""

    def __init__(self, url: str, config: Optional[ScraperConfig] = None):
        """
        Inizializza lo scraper

        Args:
            url: URL della pagina con la lista emendamenti
            config: Configurazione (opzionale, usa default se non specificato)
        """
        self.url = url
        self.config = config or ScraperConfig()
        self.url_parser = URLParser(url)
        self.extractor = EmendamentoExtractor(self.url_parser, self.config)

        # Per gestione backup e thread-safety
        self.lock = threading.Lock()
        self.emendamenti: List[Dict] = []
        self.elaborati: Set[str] = set()
        self.counter = {'completed': 0}

    def extract_ids(self) -> List[str]:
        """
        Estrae gli ID di tutti gli emendamenti dalla pagina principale

        Returns:
            Lista di ID emendamenti
        """
        driver_factory = ChromeDriver(self.config, use_page_load_timeout=False)
        driver = driver_factory.create()

        try:
            logger.info("Caricamento della pagina principale...")

            try:
                driver.get(self.url)
            except Exception as e:
                logger.warning(f"Timeout durante caricamento: {e}")
                try:
                    driver.execute_script("window.stop();")
                except:
                    pass

            logger.info(f"Attendo {self.config.wait_after_load} secondi...")
            time.sleep(self.config.wait_after_load)

            # Attendi elementi
            try:
                wait = WebDriverWait(driver, 10)
                wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
                logger.info("Body della pagina caricato")
            except Exception as e:
                logger.warning(f"Timeout su wait condition: {e}")

            # Salva per debug
            if self.config.save_html_pages:
                html_path = self.config.output_dir / "html" / "pagina_principale.html"
                with open(html_path, "w", encoding="utf-8") as f:
                    f.write(driver.page_source)
                logger.info(f"Pagina principale salvata: {html_path}")

            # Estrai ID
            emendamento_ids = EmendamentoParser.extract_ids_from_html(driver.page_source)

            if emendamento_ids:
                logger.info(f" Trovati {len(emendamento_ids)} ID di emendamenti")
                logger.info(f"Primi 10 ID: {emendamento_ids[:10]}")
            else:
                logger.error(" Nessun ID trovato!")

            return emendamento_ids

        except Exception as e:
            logger.error(f"Errore durante estrazione ID: {e}", exc_info=True)
            return []

        finally:
            driver.quit()

    def load_backup(self) -> bool:
        """
        Carica il backup se esiste

        Returns:
            True se backup caricato, False altrimenti
        """
        backup_path = self.config.output_dir / "backup" / "emendamenti_backup.json"
        try:
            with open(backup_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.emendamenti = data
                self.elaborati = {em['id'] for em in data}
                self.counter['completed'] = len(data)
                logger.info(f"Backup caricato: {len(data)} emendamenti già elaborati")
                return True
        except (FileNotFoundError, json.JSONDecodeError):
            logger.info("Nessun backup trovato")
            return False

    def save_backup(self):
        """Salva un backup dei dati"""
        if not self.config.save_backup:
            return

        backup_path = self.config.output_dir / "backup" / "emendamenti_backup.json"
        with open(backup_path, 'w', encoding='utf-8') as f:
            json.dump(self.emendamenti, f, ensure_ascii=False, indent=2)
        logger.info(f"Backup salvato: {len(self.emendamenti)} emendamenti")

    def _process_with_progress(self, emendamento_id: str, total: int) -> Dict:
        """Wrapper per estrazione con progress tracking"""
        result = self.extractor.extract_single(emendamento_id)

        with self.lock:
            self.emendamenti.append(result)
            self.elaborati.add(emendamento_id)
            self.counter['completed'] += 1

            progress = (self.counter['completed'] / total) * 100
            logger.info(f"Progresso: {self.counter['completed']}/{total} ({progress:.1f}%)")

            if self.counter['completed'] % self.config.backup_interval == 0:
                self.save_backup()

        return result

    def extract_all(self) -> List[Dict]:
        """
        Estrae tutti gli emendamenti

        Returns:
            Lista di dizionari con tutti gli emendamenti
        """
        logger.info("="*60)
        logger.info("SCRAPER EMENDAMENTI CAMERA DEI DEPUTATI")
        logger.info("="*60)

        # Estrai ID
        emendamento_ids = self.extract_ids()

        if not emendamento_ids:
            logger.error("Nessun ID trovato. Interruzione.")
            return []

        logger.info(f"Pronti ad estrarre {len(emendamento_ids)} emendamenti")

        # Carica backup
        self.load_backup()

        # Filtra già elaborati
        ids_da_elaborare = [em_id for em_id in emendamento_ids if em_id not in self.elaborati]
        logger.info(f"Da elaborare: {len(ids_da_elaborare)}")

        if not ids_da_elaborare:
            logger.info("Tutti già elaborati!")
            return self.emendamenti

        # Elaborazione parallela
        logger.info(f"Avvio con {self.config.max_workers} thread...")

        with concurrent.futures.ThreadPoolExecutor(max_workers=self.config.max_workers) as executor:
            futures = [
                executor.submit(self._process_with_progress, em_id, len(emendamento_ids))
                for em_id in ids_da_elaborare
            ]
            concurrent.futures.wait(futures)

        logger.info("Completato!")
        self.save_backup()

        return self.emendamenti

    def get_results(self) -> List[Dict]:
        """
        Restituisce i risultati correnti

        Returns:
            Lista di emendamenti estratti
        """
        return self.emendamenti
