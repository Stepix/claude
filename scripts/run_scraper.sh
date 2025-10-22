#!/bin/bash
# Script per eseguire lo scraper emendamenti

set -e  # Exit on error

# Colori per output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Directory del progetto
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$( cd "$SCRIPT_DIR/.." && pwd )"

echo -e "${GREEN}====================================${NC}"
echo -e "${GREEN}Scraper Emendamenti Camera Deputati${NC}"
echo -e "${GREEN}====================================${NC}"
echo ""

# Controlla se Python è installato
if ! command -v python3 &> /dev/null; then
    echo -e "${RED} Python 3 non trovato!${NC}"
    echo "Installa Python 3.8 o superiore"
    exit 1
fi

echo -e "${GREEN} Python 3 trovato${NC}"
python3 --version

# Vai nella directory del progetto
cd "$PROJECT_DIR"

# Controlla se il virtual environment esiste
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}! Virtual environment non trovato${NC}"
    echo "Creazione virtual environment..."
    python3 -m venv venv
    echo -e "${GREEN} Virtual environment creato${NC}"
fi

# Attiva virtual environment
echo "Attivazione virtual environment..."
source venv/bin/activate

# Controlla se le dipendenze sono installate
if ! python -c "import requests, bs4, pandas, selenium" 2>/dev/null; then
    echo -e "${YELLOW}! Installazione dipendenze...${NC}"
    pip install -r requirements.txt
    echo -e "${GREEN} Dipendenze installate${NC}"
else
    echo -e "${GREEN} Dipendenze già installate${NC}"
fi

# Controlla argomenti
if [ $# -eq 0 ]; then
    echo ""
    echo "Uso: $0 <URL>"
    echo ""
    echo "Esempio:"
    echo "  $0 'https://documenti.camera.it/apps/emendamenti/...'"
    echo ""
    echo "Oppure con opzioni:"
    echo "  $0 <URL> --workers 8 --output miei_dati"
    echo ""
    exit 1
fi

# Esegui lo scraper
echo ""
echo -e "${GREEN}Avvio scraper...${NC}"
echo ""

python -m scraper_emendamenti.cli "$@"

EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    echo ""
    echo -e "${GREEN} Scraping completato con successo!${NC}"
else
    echo ""
    echo -e "${RED} Errore durante lo scraping (exit code: $EXIT_CODE)${NC}"
fi

exit $EXIT_CODE
