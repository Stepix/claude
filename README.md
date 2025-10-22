# Scraper Emendamenti Camera dei Deputati

Sistema completo per lo scraping e l'analisi degli emendamenti dalla Camera dei Deputati italiana.

## Caratteristiche

- **Scraping Automatico**: Estrae automaticamente tutti gli emendamenti da un URL
- **Parsing Intelligente**: Estrae metadati (legislatura, atto, commissione) direttamente dall'URL
- **Elaborazione Parallela**: Utilizza thread multipli per velocizzare l'estrazione
- **Gestione Errori**: Sistema di retry automatico con backup incrementali
- **Formati Multipli**: Esporta in CSV, JSON, Excel
- **Notebook Jupyter**: Include notebook per analisi interattiva
- **CLI Completa**: Interfaccia a riga di comando con molte opzioni
- **Configurabile**: Supporta configurazioni personalizzate via JSON

## Installazione

### Requisiti

- Python 3.8+
- Chrome/Chromium browser
- ChromeDriver (per Selenium)

### Setup Base

```bash
# Clona il repository
git clone https://github.com/yourusername/scraper-emendamenti.git
cd scraper-emendamenti

# Crea virtual environment
python3 -m venv venv
source venv/bin/activate  # Su Windows: venv\Scripts\activate

# Installa dipendenze
pip install -r requirements.txt

# Oppure installa il package
pip install -e .
```

### Setup per Jupyter Notebook

```bash
# Installa dipendenze extra per notebook
pip install -r requirements.txt
pip install jupyter matplotlib seaborn

# Avvia Jupyter
jupyter notebook notebooks/
```

## Uso

### 1. Command Line Interface (CLI)

#### Uso Base

```bash
python -m scraper_emendamenti.cli --url "https://documenti.camera.it/apps/emendamenti/..."
```

#### Con Opzioni

```bash
# Più thread per maggiore velocità
python -m scraper_emendamenti.cli --url "..." --workers 8

# Output in directory specifica
python -m scraper_emendamenti.cli --url "..." --output ./dati_emendamenti

# Modalità debug (browser visibile)
python -m scraper_emendamenti.cli --url "..." --debug

# Con configurazione personalizzata
python -m scraper_emendamenti.cli --url "..." --config config/config.json

# Esporta anche in Excel
python -m scraper_emendamenti.cli --url "..." --excel

# Output verbose
python -m scraper_emendamenti.cli --url "..." --verbose
```

#### Usando lo Script Shell

```bash
# Rende più semplice l'uso con gestione automatica del virtual environment
./scripts/run_scraper.sh "https://documenti.camera.it/apps/emendamenti/..."
```

### 2. Uso Programmatico (Python)

#### Esempio Base

```python
from scraper_emendamenti import EmendamentiScraper
from pathlib import Path

# URL della pagina
url = "https://documenti.camera.it/apps/emendamenti/..."

# Crea scraper
scraper = EmendamentiScraper(url=url)

# Estrai tutti gli emendamenti
emendamenti = scraper.extract_all()

# Salva risultati
from scraper_emendamenti.utils import save_results
save_results(emendamenti, output_dir=Path("output"))

print(f"Estratti {len(emendamenti)} emendamenti")
```

#### Con Configurazione Personalizzata

```python
from scraper_emendamenti import EmendamentiScraper, ScraperConfig
from pathlib import Path

# Configurazione custom
config = ScraperConfig(
    max_workers=8,          # 8 thread paralleli
    headless=True,          # Browser invisibile
    save_html_pages=True,   # Salva HTML per debug
    output_dir=Path("output_custom")
)

scraper = EmendamentiScraper(url=url, config=config)
emendamenti = scraper.extract_all()
```

#### Estrazione Solo ID

```python
# Se vuoi solo vedere quali emendamenti ci sono
scraper = EmendamentiScraper(url=url)
ids = scraper.extract_ids()
print(f"Trovati {len(ids)} emendamenti: {ids[:10]}")
```

### 3. Jupyter Notebook

Sono inclusi notebook pronti all'uso:

```bash
jupyter notebook notebooks/
```

- **01_scraping_base.ipynb**: Tutorial completo per lo scraping
- **02_analisi_avanzata.ipynb**: Analisi statistiche e testuali approfondite

I notebook includono:
- Setup guidato
- Estrazione emendamenti
- Analisi per presentatori
- Analisi per articolo
- Ricerca testuale
- Visualizzazioni
- Export in vari formati

### 4. Esempi

Nella directory `examples/` trovi script di esempio:

```bash
python examples/example_usage.py
```

Esempi inclusi:
1. Uso base
2. Configurazione personalizzata
3. Estrazione solo ID
4. Batch specifico
5. Parsing URL
6. Gestione errori
7. Config da file

## Struttura del Progetto

```
scraper-emendamenti/
│
├── src/scraper_emendamenti/    # Codice sorgente principale
│   ├── __init__.py             # Exports pubblici
│   ├── config.py               # Configurazioni
│   ├── parser.py               # Parser URL e HTML
│   ├── scraper.py              # Logica scraping
│   ├── utils.py                # Utilities
│   └── cli.py                  # Command line interface
│
├── notebooks/                  # Jupyter notebooks
│   ├── 01_scraping_base.ipynb
│   └── 02_analisi_avanzata.ipynb
│
├── config/                     # File di configurazione
│   └── config_example.json
│
├── examples/                   # Script di esempio
│   └── example_usage.py
│
├── scripts/                    # Script utilities
│   └── run_scraper.sh          # Script bash per avvio
│
├── data/                       # Directory dati
│   ├── raw/                    # Dati grezzi
│   └── processed/              # Dati elaborati
│
├── output/                     # Output dello scraper
│   ├── logs/                   # File di log
│   ├── html/                   # HTML salvati (debug)
│   └── backup/                 # Backup automatici
│
├── tests/                      # Test unitari
│
├── requirements.txt            # Dipendenze Python
├── setup.py                    # Setup package
├── .gitignore                  # Git ignore
└── README.md                   # Questo file
```

## Configurazione

### File di Configurazione JSON

Crea un file `config.json`:

```json
{
  "max_workers": 4,
  "page_load_timeout": 60,
  "wait_after_load": 8,
  "retry_attempts": 3,
  "backup_interval": 10,
  "headless": true,
  "disable_images": true,
  "output_dir": "output",
  "save_html_pages": false,
  "save_backup": true
}
```

### Parametri di Configurazione

- **max_workers**: Numero di thread paralleli (default: 4)
- **page_load_timeout**: Timeout caricamento pagina in secondi (default: 60)
- **wait_after_load**: Attesa dopo caricamento in secondi (default: 8)
- **retry_attempts**: Tentativi di retry per errori (default: 3)
- **backup_interval**: Salva backup ogni N emendamenti (default: 10)
- **headless**: Browser invisibile (default: true)
- **disable_images**: Disabilita immagini per velocità (default: true)
- **output_dir**: Directory di output (default: "output")
- **save_html_pages**: Salva HTML per debug (default: false)
- **save_backup**: Abilita backup automatici (default: true)

### Configurazioni Predefinite

Il package include 3 configurazioni predefinite:

```python
from scraper_emendamenti.config import (
    PRODUCTION_CONFIG,   # Per uso in produzione
    DEBUG_CONFIG,        # Per debugging
    NOTEBOOK_CONFIG      # Ottimizzata per notebook
)
```

## Output

Lo scraper produce diversi file:

### Dati

- **CSV**: `emendamenti_LEG_ATTO_DATA_TIMESTAMP.csv`
- **JSON**: `emendamenti_LEG_ATTO_DATA_TIMESTAMP.json`
- **Excel** (opzionale): `emendamenti_LEG_ATTO_DATA_TIMESTAMP.xlsx`

### Log

- **Log file**: `output/logs/scraper_TIMESTAMP.log`
- Contiene informazioni dettagliate sull'esecuzione

### Backup

- **Backup incrementali**: `output/backup/emendamenti_backup.json`
- Salvati automaticamente durante l'estrazione
- Permettono di riprendere dopo interruzioni

### HTML Debug (opzionale)

- **Pagine salvate**: `output/html/`
- Utile per debugging del parser

## Formato Dati

Ogni emendamento estratto contiene:

```python
{
    "id": "1.1",                           # ID emendamento
    "presentatori": "Nome Cognome, ...",   # Presentatori
    "articolo": "1",                       # Articolo riferimento
    "tipo": "Emendamento",                 # Tipo
    "stato": "Presentato",                 # Stato
    "testo": "Testo completo...",          # Testo emendamento
    "url": "https://...",                  # URL originale
    "data_estrazione": "2025-01-15T...",   # Timestamp estrazione
    "legislatura": "19",                   # Legislatura
    "numero_atto": "2308",                 # Numero atto
    "commissione": "0111",                 # Commissione
    "data_seduta": "20250331",             # Data seduta
    "tipo_seduta": "1",                    # Tipo seduta
    "sede_esame": "referente"              # Sede esame
}
```

## Analisi Dati

### Con Pandas

```python
import pandas as pd

# Carica CSV
df = pd.read_csv("output/emendamenti_19_2308_20250331_TIMESTAMP.csv")

# Statistiche base
print(df.describe())

# Top 10 presentatori
print(df['presentatori'].value_counts().head(10))

# Emendamenti per articolo
print(df['articolo'].value_counts())

# Filtra per presentatore
df_filtrato = df[df['presentatori'].str.contains('Rossi')]
```

### Con i Notebook

Usa i notebook inclusi per analisi avanzate:
- Statistiche testuali
- Analisi parole chiave
- Matrici presentatori x articoli
- Visualizzazioni
- Export personalizzati

## Troubleshooting

### Chrome/ChromeDriver

Se hai errori con Chrome:

```bash
# Su Ubuntu/Debian
sudo apt-get update
sudo apt-get install chromium-browser chromium-chromedriver

# Su macOS
brew install chromedriver

# Verifica installazione
chromedriver --version
```

### Timeout

Se vedi molti timeout:

- Aumenta `page_load_timeout` nella configurazione
- Riduci `max_workers` (meno thread = più stabile)
- Aumenta `wait_after_load`

### Nessun ID Trovato

Se non trova emendamenti:

1. Verifica l'URL (deve essere completo con tutti i parametri)
2. Attiva `save_html_pages=True` per vedere il HTML scaricato
3. Controlla i log in `output/logs/`

### Errori di Estrazione

Il sistema riprova automaticamente, ma se persistono:

- Attiva modalità debug: `--debug`
- Controlla il backup: `output/backup/emendamenti_backup.json`
- Riduci il numero di worker

## Performance

### Tempi Indicativi

- 10 emendamenti: ~2-3 minuti
- 50 emendamenti: ~10-15 minuti
- 100 emendamenti: ~20-30 minuti

### Ottimizzazione

Per velocizzare:

```python
config = ScraperConfig(
    max_workers=8,           # Più thread (se hai buona connessione)
    disable_images=True,     # Disabilita immagini
    save_html_pages=False,   # Non salvare HTML
    wait_after_load=3        # Riduci attesa (rischio errori)
)
```

## Sviluppo

### Setup Ambiente Dev

```bash
# Installa dipendenze dev
pip install -e ".[dev]"

# Esegui test
pytest tests/

# Formattazione codice
black src/

# Linting
flake8 src/

# Type checking
mypy src/
```

### Contribuire

1. Fork del repository
2. Crea branch feature (`git checkout -b feature/AmazingFeature`)
3. Commit delle modifiche (`git commit -m 'Add AmazingFeature'`)
4. Push al branch (`git push origin feature/AmazingFeature`)
5. Apri Pull Request

## Licenza

MIT License - vedi file LICENSE

## Crediti

Sviluppato da Claude per analisi legislativa.

## Supporto

Per problemi o domande:
- Apri una issue su GitHub
- Consulta la documentazione nei notebook
- Vedi gli esempi in `examples/`

## Changelog

### v1.0.0 (2025-01-15)

- Release iniziale
- Scraping completo emendamenti
- CLI e API Python
- Notebook Jupyter
- Export CSV/JSON/Excel
- Configurazioni multiple
- Gestione errori e retry
- Backup automatici

## TODO

- [ ] Supporto per altri tipi di documenti parlamentari
- [ ] API REST per servizio web
- [ ] Dashboard web interattiva
- [ ] Analisi NLP avanzata del testo
- [ ] Export in altri formati (XML, PDF)
- [ ] Integrazione con database
- [ ] Scheduler per aggiornamenti automatici
- [ ] Notifiche email/Telegram

---

**Note**: Questo strumento è per scopi educativi e di ricerca. Rispetta sempre i termini di servizio del sito della Camera dei Deputati.
