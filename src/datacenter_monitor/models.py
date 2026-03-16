"""
Modelli dati per il monitoraggio del mercato datacenter in Italia.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional
import json


@dataclass
class Company:
    """Rappresenta un'azienda nel mercato datacenter italiano."""

    name: str
    description: str
    website: Optional[str] = None
    headquarters: Optional[str] = None  # Sede principale (città/paese)
    presence_italy: Optional[str] = None  # Descrizione presenza in Italia
    tier: Optional[str] = None  # Tier del datacenter (es: Tier III, Tier IV)
    certifications: list[str] = field(default_factory=list)
    founded_year: Optional[int] = None
    employees_range: Optional[str] = None  # es: "1000-5000"
    market_segment: Optional[str] = None  # Colocation, Cloud, Edge, HPC, etc.
    key_clients: list[str] = field(default_factory=list)
    locations_italy: list[str] = field(default_factory=list)  # Città datacenter in IT

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class NewsItem:
    """Una notizia o aggiornamento su un'azienda."""

    title: str
    summary: str
    date: Optional[str] = None
    source: Optional[str] = None
    url: Optional[str] = None
    category: Optional[str] = None  # Investimento, Espansione, Partnership, etc.
    relevance_italy: bool = True  # Se la notizia riguarda attività in Italia

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class CompanyActivity:
    """Attività recenti e movimenti di mercato di un'azienda."""

    company_name: str
    analysis_date: str
    market_position: Optional[str] = None  # Posizione attuale nel mercato IT
    recent_news: list[NewsItem] = field(default_factory=list)
    investments: list[str] = field(default_factory=list)  # Investimenti recenti
    expansions: list[str] = field(default_factory=list)  # Espansioni/nuovi datacenter
    partnerships: list[str] = field(default_factory=list)  # Partnership chiave
    strategic_focus: Optional[str] = None  # Focus strategico attuale
    growth_signals: list[str] = field(default_factory=list)  # Segnali di crescita
    challenges: list[str] = field(default_factory=list)  # Sfide identificate
    italy_strategy: Optional[str] = None  # Strategia specifica per il mercato IT
    overall_sentiment: Optional[str] = None  # Positivo / Neutro / Negativo

    def to_dict(self) -> dict:
        d = asdict(self)
        return d


@dataclass
class MarketTrend:
    """Trend identificato nel mercato datacenter italiano."""

    trend_name: str
    description: str
    impact: str  # Alto / Medio / Basso
    companies_involved: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class MarketReport:
    """Report completo del mercato datacenter in Italia."""

    generated_at: str
    report_period: str  # es: "Q1 2025", "Marzo 2025"
    executive_summary: str
    companies: list[Company] = field(default_factory=list)
    activities: list[CompanyActivity] = field(default_factory=list)
    market_trends: list[MarketTrend] = field(default_factory=list)
    top_investments: list[str] = field(default_factory=list)
    key_players: list[str] = field(default_factory=list)  # Aziende più attive
    market_size_notes: Optional[str] = None
    outlook: Optional[str] = None  # Prospettive di mercato
    sources_consulted: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    @classmethod
    def create_new(cls, period: Optional[str] = None) -> "MarketReport":
        now = datetime.now()
        if period is None:
            period = now.strftime("%B %Y")
        return cls(
            generated_at=now.isoformat(),
            report_period=period,
            executive_summary="",
        )
