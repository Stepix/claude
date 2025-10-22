# Quick Start - Scraper Emendamenti

Guida rapida per iniziare subito!

## 1. Installazione Veloce

```bash
# Clona e entra nella directory
git clone <repository-url>
cd scraper-emendamenti

# Setup automatico
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Primo Scraping

### Metodo 1: Script Shell (più semplice)

```bash
./scripts/run_scraper.sh "TUO_URL_QUI"
```

### Metodo 2: Python Diretto

```bash
python -m scraper_emendamenti.cli --url "TUO_URL_QUI"
```

### Metodo 3: Python Script

Crea `scrape.py`:

```python
from scraper_emendamenti import EmendamentiScraper

url = "TUO_URL_QUI"
scraper = EmendamentiScraper(url=url)
emendamenti = scraper.extract_all()

print(f"✓ Estratti {len(emendamenti)} emendamenti")
```

Esegui:

```bash
python scrape.py
```

## 3. Dove Trovo i Dati?

I risultati sono in `output/`:

- `emendamenti_*.csv` - Dati in CSV
- `emendamenti_*.json` - Dati in JSON
- `logs/` - File di log
- `backup/` - Backup automatici

## 4. Analisi con Jupyter

```bash
jupyter notebook notebooks/01_scraping_base.ipynb
```

Segui il notebook passo-passo!

## 5. Opzioni Comuni

```bash
# Più veloce (8 thread)
python -m scraper_emendamenti.cli --url "..." --workers 8

# Modalità debug (vedi cosa fa)
python -m scraper_emendamenti.cli --url "..." --debug

# Output personalizzato
python -m scraper_emendamenti.cli --url "..." --output miei_dati

# Con Excel
python -m scraper_emendamenti.cli --url "..." --excel
```

## 6. Problemi Comuni

### "ChromeDriver not found"

```bash
# Ubuntu/Debian
sudo apt-get install chromium-chromedriver

# macOS
brew install chromedriver
```

### "Nessun emendamento trovato"

1. Controlla che l'URL sia completo
2. Prova con `--debug` per vedere cosa scarica
3. Guarda i log in `output/logs/`

### Timeout frequenti

```bash
# Usa meno thread
python -m scraper_emendamenti.cli --url "..." --workers 2
```

## 7. Prossimi Passi

- Leggi il `README.md` completo per tutte le funzionalità
- Esplora gli esempi in `examples/`
- Prova i notebook per analisi avanzate
- Personalizza la configurazione in `config/`

## Supporto Rapido

```bash
# Aiuto CLI
python -m scraper_emendamenti.cli --help

# Esempi
python examples/example_usage.py

# Test se tutto funziona
python -c "from scraper_emendamenti import EmendamentiScraper; print('✓ OK')"
```

---

**Pronto in 5 minuti!** 🚀
