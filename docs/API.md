# API Documentation

Documentazione completa dell'API Python.

## Moduli Principali

### scraper_emendamenti

Modulo principale con tutti gli export pubblici.

```python
from scraper_emendamenti import (
    EmendamentiScraper,      # Scraper principale
    EmendamentoExtractor,    # Estrattore singolo
    URLParser,               # Parser URL
    ScraperConfig,           # Configurazione
    setup_logging,           # Setup logging
    save_results            # Salvataggio risultati
)
```

## EmendamentiScraper

### Costruttore

```python
EmendamentiScraper(url: str, config: Optional[ScraperConfig] = None)
```

**Parametri:**
- `url` (str): URL della pagina con lista emendamenti
- `config` (ScraperConfig, optional): Configurazione personalizzata

**Esempio:**

```python
scraper = EmendamentiScraper(
    url="https://documenti.camera.it/...",
    config=ScraperConfig(max_workers=8)
)
```

### Metodi

#### extract_all()

Estrae tutti gli emendamenti dalla pagina.

```python
def extract_all() -> List[Dict]
```

**Returns:** Lista di dizionari con i dati degli emendamenti

**Esempio:**

```python
emendamenti = scraper.extract_all()
print(f"Estratti {len(emendamenti)} emendamenti")
```

#### extract_ids()

Estrae solo gli ID degli emendamenti.

```python
def extract_ids() -> List[str]
```

**Returns:** Lista di ID emendamenti

**Esempio:**

```python
ids = scraper.extract_ids()
print(f"Trovati: {ids}")
```

#### get_results()

Restituisce i risultati correnti.

```python
def get_results() -> List[Dict]
```

**Returns:** Lista di emendamenti estratti finora

#### load_backup()

Carica un backup precedente.

```python
def load_backup() -> bool
```

**Returns:** True se backup caricato, False altrimenti

#### save_backup()

Salva un backup dei dati correnti.

```python
def save_backup() -> None
```

### Proprietà

- `url_parser`: URLParser - Parser URL configurato
- `config`: ScraperConfig - Configurazione attuale
- `emendamenti`: List[Dict] - Lista emendamenti estratti
- `elaborati`: Set[str] - Set di ID già elaborati

## EmendamentoExtractor

Estrattore per singoli emendamenti.

### Costruttore

```python
EmendamentoExtractor(url_parser: URLParser, config: ScraperConfig)
```

### Metodi

#### extract_single()

Estrae un singolo emendamento.

```python
def extract_single(emendamento_id: str, retry_count: int = 0) -> Dict
```

**Parametri:**
- `emendamento_id` (str): ID dell'emendamento
- `retry_count` (int): Numero retry già effettuati

**Returns:** Dizionario con dati emendamento

**Esempio:**

```python
extractor = EmendamentoExtractor(url_parser, config)
emendamento = extractor.extract_single("1.1")
```

#### extract_batch()

Estrae un batch di emendamenti in parallelo.

```python
def extract_batch(emendamento_ids: List[str]) -> List[Dict]
```

**Parametri:**
- `emendamento_ids` (List[str]): Lista di ID da estrarre

**Returns:** Lista di dizionari con dati

**Esempio:**

```python
emendamenti = extractor.extract_batch(["1.1", "1.2", "2.1"])
```

## URLParser

Parser per URL della Camera dei Deputati.

### Costruttore

```python
URLParser(url: str)
```

**Parametri:**
- `url` (str): URL completo della pagina

**Esempio:**

```python
parser = URLParser("https://documenti.camera.it/...")
print(f"Legislatura: {parser.legislatura}")
print(f"Atto: {parser.numero_atto}")
```

### Proprietà

- `legislatura` (str): Numero legislatura
- `numero_atto` (str): Numero atto
- `commissione` (str): Codice commissione
- `data_seduta` (str): Data seduta
- `tipo_seduta` (str): Tipo seduta
- `sede_esame` (str): Sede esame

### Metodi

#### build_emendamento_url()

Costruisce URL per un emendamento specifico.

```python
def build_emendamento_url(emendamento_id: str) -> str
```

**Parametri:**
- `emendamento_id` (str): ID emendamento

**Returns:** URL completo

**Esempio:**

```python
url = parser.build_emendamento_url("1.1")
```

#### get_output_prefix()

Genera prefisso per file di output.

```python
def get_output_prefix() -> str
```

**Returns:** Prefisso nel formato "emendamenti_LEG_ATTO_DATA"

#### get_metadata()

Restituisce metadati come dizionario.

```python
def get_metadata() -> Dict[str, str]
```

**Returns:** Dizionario con tutti i metadati

## ScraperConfig

Dataclass per configurazione dello scraper.

### Costruttore

```python
ScraperConfig(
    max_workers: int = 4,
    page_load_timeout: int = 60,
    wait_after_load: int = 8,
    retry_attempts: int = 3,
    backup_interval: int = 10,
    headless: bool = True,
    disable_images: bool = True,
    output_dir: Path = Path("output"),
    save_html_pages: bool = False,
    save_backup: bool = True,
    user_agent: str = "..."
)
```

**Esempio:**

```python
config = ScraperConfig(
    max_workers=8,
    headless=True,
    output_dir=Path("miei_output")
)
```

### Metodi

#### from_dict()

Crea config da dizionario.

```python
@classmethod
def from_dict(cls, config_dict: dict) -> 'ScraperConfig'
```

**Esempio:**

```python
config = ScraperConfig.from_dict({
    "max_workers": 8,
    "headless": True
})
```

#### to_dict()

Converte config in dizionario.

```python
def to_dict() -> dict
```

**Esempio:**

```python
config_dict = config.to_dict()
```

### Configurazioni Predefinite

```python
from scraper_emendamenti.config import (
    PRODUCTION_CONFIG,   # Produzione
    DEBUG_CONFIG,        # Debug
    NOTEBOOK_CONFIG      # Notebook
)
```

## Utility Functions

### setup_logging()

Configura il sistema di logging.

```python
def setup_logging(output_dir: Path, level: int = logging.INFO) -> logging.Logger
```

**Parametri:**
- `output_dir` (Path): Directory per log
- `level` (int): Livello logging

**Returns:** Logger configurato

**Esempio:**

```python
logger = setup_logging(Path("output"), level=logging.DEBUG)
```

### save_results()

Salva risultati in vari formati.

```python
def save_results(
    emendamenti: List[Dict],
    output_dir: Path,
    prefix: str = "emendamenti",
    save_csv: bool = True,
    save_json: bool = True,
    save_excel: bool = False
) -> List[Path]
```

**Parametri:**
- `emendamenti` (List[Dict]): Dati da salvare
- `output_dir` (Path): Directory output
- `prefix` (str): Prefisso file
- `save_csv` (bool): Salva CSV
- `save_json` (bool): Salva JSON
- `save_excel` (bool): Salva Excel

**Returns:** Lista di file salvati

**Esempio:**

```python
files = save_results(
    emendamenti,
    Path("output"),
    prefix="emendamenti_2024",
    save_excel=True
)
```

### print_statistics()

Stampa statistiche sui risultati.

```python
def print_statistics(emendamenti: List[Dict]) -> None
```

**Esempio:**

```python
print_statistics(emendamenti)
```

### analyze_emendamenti()

Crea DataFrame con analisi.

```python
def analyze_emendamenti(emendamenti: List[Dict]) -> pd.DataFrame
```

**Returns:** DataFrame pandas con analisi

**Esempio:**

```python
df_analisi = analyze_emendamenti(emendamenti)
print(df_analisi.describe())
```

## Struttura Dati Emendamento

Ogni emendamento è un dizionario con questa struttura:

```python
{
    "id": str,                    # ID emendamento (es. "1.1")
    "presentatori": str,          # Nomi presentatori
    "articolo": str,              # Articolo di riferimento
    "tipo": str,                  # Tipo emendamento
    "stato": str,                 # Stato corrente
    "testo": str,                 # Testo completo
    "url": str,                   # URL originale
    "data_estrazione": str,       # ISO timestamp
    "legislatura": str,           # Numero legislatura
    "numero_atto": str,           # Numero atto
    "commissione": str,           # Codice commissione
    "data_seduta": str,           # Data seduta
    "tipo_seduta": str,           # Tipo seduta
    "sede_esame": str            # Sede esame
}
```

## Gestione Errori

Il package può sollevare queste eccezioni:

- `ValueError`: Parametri non validi
- `FileNotFoundError`: File non trovato
- `json.JSONDecodeError`: Errore parsing JSON
- `selenium.common.exceptions.*`: Errori Selenium
- `requests.exceptions.*`: Errori network

**Esempio gestione:**

```python
try:
    scraper = EmendamentiScraper(url=url)
    emendamenti = scraper.extract_all()
except ValueError as e:
    print(f"Errore parametri: {e}")
except Exception as e:
    print(f"Errore generico: {e}")
```

## Thread Safety

EmendamentiScraper usa lock interni per operazioni thread-safe:

- `extract_all()` è thread-safe
- `save_backup()` è thread-safe
- Accesso a `emendamenti` e `elaborati` è protetto

## Performance Tips

```python
# Veloce ma meno stabile
config = ScraperConfig(
    max_workers=8,
    wait_after_load=2
)

# Lento ma più affidabile
config = ScraperConfig(
    max_workers=2,
    wait_after_load=10,
    retry_attempts=5
)
```

## Esempi Completi

Vedi directory `examples/` per script completi.
