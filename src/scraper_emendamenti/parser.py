"""
Parser per URL e dati degli emendamenti
"""

import re
import logging
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
from typing import Dict, Optional
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class URLParser:
    """Parser automatico dell'URL per estrarre i parametri"""

    def __init__(self, url: str):
        """
        Inizializza il parser con un URL

        Args:
            url: URL completo della pagina degli emendamenti
        """
        self.url = url
        self.legislatura = "Unknown"
        self.numero_atto = "Unknown"
        self.commissione = "Unknown"
        self.contenitore_portante = ""
        self.tipo_seduta = "1"
        self.sede_esame = "referente"
        self.urn_testo = ""
        self.data_seduta = ""
        self.tipo_lista = "1"
        self.base_url = "https://documenti.camera.it/apps/emendamenti/getPropostaEmendativa.aspx"

        self.parse_url()

    def parse_url(self):
        """Estrae tutti i parametri dall'URL"""
        try:
            parsed = urlparse(self.url)
            params = parse_qs(parsed.query)

            # Estrai parametri singoli (il parse_qs ritorna liste)
            self.contenitore_portante = params.get('contenitorePortante', [''])[0]
            self.tipo_seduta = params.get('tipoSeduta', ['1'])[0]
            self.sede_esame = params.get('sedeEsame', ['referente'])[0]
            self.urn_testo = params.get('urnTestoRiferimento', [''])[0]
            self.data_seduta = params.get('dataSeduta', [''])[0]
            self.tipo_lista = params.get('tipoListaEmendamenti', ['1'])[0]

            # Estrai legislatura e numero atto dal contenitorePortante
            # Formato: leg.19.eme.ac.2308
            if self.contenitore_portante:
                match = re.search(r'leg\.(\d+)\.eme\.ac\.(\d+)', self.contenitore_portante)
                if match:
                    self.legislatura = match.group(1)
                    self.numero_atto = match.group(2)

            # Estrai commissione dall'URN
            # Formato: urn:leg:19:2308:null:null:com:0111:referente
            if self.urn_testo:
                match = re.search(r':com:(\d+):', self.urn_testo)
                if match:
                    self.commissione = match.group(1)

            logger.info("="*60)
            logger.info("PARAMETRI ESTRATTI DALL'URL:")
            logger.info(f"Legislatura: {self.legislatura}")
            logger.info(f"Numero atto: {self.numero_atto}")
            logger.info(f"Commissione: {self.commissione}")
            logger.info(f"Data seduta: {self.data_seduta}")
            logger.info(f"Tipo seduta: {self.tipo_seduta}")
            logger.info(f"Sede esame: {self.sede_esame}")
            logger.info("="*60)

        except Exception as e:
            logger.error(f"Errore durante parsing URL: {e}")
            raise

    def build_emendamento_url(self, emendamento_id: str) -> str:
        """
        Costruisce l'URL per un singolo emendamento

        Args:
            emendamento_id: ID dell'emendamento (es. "1.1")

        Returns:
            URL completo dell'emendamento
        """
        params = {
            'contenitorePortante': self.contenitore_portante,
            'tipoSeduta': self.tipo_seduta,
            'sedeEsame': self.sede_esame,
            'urnTestoRiferimento': self.urn_testo,
            'dataSeduta': self.data_seduta,
            'idPropostaEmendativa': emendamento_id,
            'position': self.data_seduta
        }

        url_parts = list(urlparse(self.base_url))
        url_parts[4] = urlencode(params)
        return urlunparse(url_parts)

    def get_output_prefix(self) -> str:
        """
        Genera un prefisso per i file di output

        Returns:
            Prefisso nel formato "emendamenti_LEG_ATTO_DATA"
        """
        return f"emendamenti_{self.legislatura}_{self.numero_atto}_{self.data_seduta}"

    def get_metadata(self) -> Dict[str, str]:
        """
        Restituisce i metadati come dizionario

        Returns:
            Dizionario con i metadati estratti
        """
        return {
            'legislatura': self.legislatura,
            'numero_atto': self.numero_atto,
            'commissione': self.commissione,
            'data_seduta': self.data_seduta,
            'tipo_seduta': self.tipo_seduta,
            'sede_esame': self.sede_esame,
            'url_sorgente': self.url
        }


class EmendamentoParser:
    """Parser per estrarre dati da una pagina di emendamento"""

    @staticmethod
    def extract_from_html(html: str, emendamento_id: str, url: str, metadata: Dict[str, str]) -> Dict:
        """
        Estrae i dati di un emendamento dalla pagina HTML

        Args:
            html: Codice HTML della pagina
            emendamento_id: ID dell'emendamento
            url: URL della pagina
            metadata: Metadati aggiuntivi (legislatura, atto, etc.)

        Returns:
            Dizionario con i dati estratti
        """
        from datetime import datetime

        soup = BeautifulSoup(html, 'html.parser')

        # Estrazione dati
        testo_emendamento = ""
        presentatori = ""
        articolo = ""
        tipo = ""
        stato = ""

        # Cerca campi specifici
        for label in soup.find_all(['label', 'span', 'div']):
            label_text = label.get_text(strip=True).lower()

            if 'presentat' in label_text or 'proponent' in label_text:
                next_elem = label.find_next(['div', 'span', 'td'])
                if next_elem:
                    presentatori += next_elem.get_text(strip=True) + " "

            elif 'articolo' in label_text or 'art.' in label_text:
                next_elem = label.find_next(['div', 'span', 'td'])
                if next_elem:
                    articolo += next_elem.get_text(strip=True) + " "

            elif 'tipo' in label_text:
                next_elem = label.find_next(['div', 'span', 'td'])
                if next_elem:
                    tipo += next_elem.get_text(strip=True) + " "

            elif 'stato' in label_text:
                next_elem = label.find_next(['div', 'span', 'td'])
                if next_elem:
                    stato += next_elem.get_text(strip=True) + " "

        # Cerca il testo dell'emendamento
        text_containers = soup.find_all(['div', 'p'], class_=lambda x: x and any(
            keyword in str(x).lower() for keyword in ['testo', 'content', 'body', 'emendamento']
        ))

        for container in text_containers:
            text = container.get_text(strip=True)
            if len(text) > 50:
                testo_emendamento += text + "\n"

        # Fallback: prendi tutto il body se non hai trovato niente
        if not (testo_emendamento or presentatori):
            main_content = soup.find('body')
            if main_content:
                testo_emendamento = main_content.get_text(separator='\n', strip=True)

        return {
            'id': emendamento_id,
            'presentatori': presentatori.strip(),
            'articolo': articolo.strip(),
            'tipo': tipo.strip(),
            'stato': stato.strip(),
            'testo': testo_emendamento.strip(),
            'url': url,
            'data_estrazione': datetime.now().isoformat(),
            **metadata
        }

    @staticmethod
    def extract_ids_from_html(html: str) -> list:
        """
        Estrae gli ID degli emendamenti dalla pagina principale

        Args:
            html: Codice HTML della pagina principale

        Returns:
            Lista di ID emendamenti trovati
        """
        soup = BeautifulSoup(html, 'html.parser')
        emendamento_ids = []

        # Metodo 1: Cerca nei link
        logger.info("Metodo 1: Cerco link con 'getPropostaEmendativa'...")
        for a in soup.find_all('a', href=True):
            href = a['href']
            if 'getPropostaEmendativa' in href:
                match = re.search(r'idPropostaEmendativa=([^&]+)', href)
                if match:
                    emendamento_id = match.group(1)
                    if emendamento_id not in emendamento_ids:
                        emendamento_ids.append(emendamento_id)

        logger.info(f"Trovati {len(emendamento_ids)} ID tramite link")

        # Metodo 2: Pattern nel testo
        if not emendamento_ids:
            logger.warning("Nessun link trovato, cerco pattern nel testo...")
            text_content = soup.get_text()
            id_patterns = re.findall(r'\b(\d+\.\d+(?:\.\d+)?)\b', text_content)
            emendamento_ids = list(dict.fromkeys(id_patterns))
            logger.info(f"Trovati {len(emendamento_ids)} ID tramite pattern")

        # Metodo 3: Tabelle
        if not emendamento_ids:
            logger.warning("Cerco in tabelle...")
            for table in soup.find_all('table'):
                cells = table.find_all(['td', 'th'])
                for cell in cells:
                    text = cell.get_text(strip=True)
                    matches = re.findall(r'\b(\d+\.\d+(?:\.\d+)?)\b', text)
                    for match in matches:
                        if match not in emendamento_ids:
                            emendamento_ids.append(match)
            logger.info(f"Trovati {len(emendamento_ids)} ID tramite tabelle")

        # Metodo 4: Eventi onclick
        if not emendamento_ids:
            logger.warning("Cerco in eventi onclick...")
            for elem in soup.find_all(onclick=True):
                onclick = elem.get('onclick', '')
                matches = re.findall(r'[\'"]([\d.]+)[\'"]', onclick)
                for match in matches:
                    if re.match(r'\d+\.\d+', match) and match not in emendamento_ids:
                        emendamento_ids.append(match)
            logger.info(f"Trovati {len(emendamento_ids)} ID tramite onclick")

        return emendamento_ids
