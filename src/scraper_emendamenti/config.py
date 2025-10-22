"""
Configurazione dello scraper
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class ScraperConfig:
    """Configurazione per lo scraper di emendamenti"""

    # Parametri di performance
    max_workers: int = 4
    """Numero di thread simultanei"""

    page_load_timeout: int = 60
    """Timeout caricamento pagina (secondi)"""

    wait_after_load: int = 8
    """Attesa dopo caricamento (secondi)"""

    retry_attempts: int = 3
    """Tentativi di retry per ogni emendamento"""

    backup_interval: int = 10
    """Salva backup ogni N emendamenti"""

    # Opzioni Chrome
    headless: bool = True
    """Esegui Chrome in background"""

    disable_images: bool = True
    """Disabilita immagini per velocità"""

    # Output
    output_dir: Path = field(default_factory=lambda: Path("output"))
    """Directory di output"""

    save_html_pages: bool = False
    """Salva pagine HTML per debug"""

    save_backup: bool = True
    """Abilita salvataggio automatico backup"""

    # User agent
    user_agent: str = (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/120.0.0.0 Safari/537.36'
    )

    def __post_init__(self):
        """Crea directory di output se non esiste"""
        self.output_dir = Path(self.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Crea subdirectory
        (self.output_dir / "logs").mkdir(exist_ok=True)
        (self.output_dir / "html").mkdir(exist_ok=True)
        (self.output_dir / "backup").mkdir(exist_ok=True)

    @classmethod
    def from_dict(cls, config_dict: dict) -> 'ScraperConfig':
        """Crea configurazione da dizionario"""
        return cls(**{k: v for k, v in config_dict.items() if k in cls.__annotations__})

    def to_dict(self) -> dict:
        """Converte configurazione in dizionario"""
        return {
            'max_workers': self.max_workers,
            'page_load_timeout': self.page_load_timeout,
            'wait_after_load': self.wait_after_load,
            'retry_attempts': self.retry_attempts,
            'backup_interval': self.backup_interval,
            'headless': self.headless,
            'disable_images': self.disable_images,
            'output_dir': str(self.output_dir),
            'save_html_pages': self.save_html_pages,
            'save_backup': self.save_backup,
            'user_agent': self.user_agent
        }


# Configurazione predefinita per ambiente produzione
PRODUCTION_CONFIG = ScraperConfig(
    max_workers=4,
    headless=True,
    disable_images=True,
    save_html_pages=False
)

# Configurazione per debug
DEBUG_CONFIG = ScraperConfig(
    max_workers=1,
    headless=False,
    disable_images=False,
    save_html_pages=True,
    wait_after_load=5
)

# Configurazione per notebook (più veloce, senza salvataggi extra)
NOTEBOOK_CONFIG = ScraperConfig(
    max_workers=2,
    headless=True,
    disable_images=True,
    save_html_pages=False,
    backup_interval=5
)
