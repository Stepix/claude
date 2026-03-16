"""
DatacenterMonitorAgent - Agent principale che usa Claude API con web search
per monitorare il mercato datacenter in Italia.
"""

import json
import logging
from datetime import datetime
from typing import Optional

import anthropic

from .models import (
    Company,
    CompanyActivity,
    MarketReport,
    MarketTrend,
    NewsItem,
)

logger = logging.getLogger(__name__)

# Strumenti web search disponibili
WEB_TOOLS = [
    {"type": "web_search_20260209", "name": "web_search"},
    {"type": "web_fetch_20260209", "name": "web_fetch"},
]


class DatacenterMonitorAgent:
    """
    Agent per il monitoraggio del mercato datacenter in Italia.

    Utilizza Claude Opus 4.6 con web search per:
    - Scoprire aziende nel mercato datacenter IT
    - Monitorare investimenti, espansioni e partnership
    - Generare report strutturati sulle attività di mercato
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        verbose: bool = False,
    ):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-opus-4-6"
        self.verbose = verbose

        if verbose:
            logging.basicConfig(level=logging.INFO)

    def _stream_with_search(self, system: str, user_prompt: str, max_tokens: int = 8000) -> str:
        """
        Esegue una richiesta a Claude con web search, in streaming.
        Restituisce il testo finale della risposta.
        """
        messages = [{"role": "user", "content": user_prompt}]

        if self.verbose:
            logger.info(f"Invio richiesta: {user_prompt[:100]}...")

        with self.client.messages.stream(
            model=self.model,
            max_tokens=max_tokens,
            system=system,
            tools=WEB_TOOLS,
            thinking={"type": "adaptive"},
            messages=messages,
        ) as stream:
            # Consuma lo stream e ottieni il messaggio finale
            final_message = stream.get_final_message()

        # Estrai il testo dalla risposta
        text_parts = []
        for block in final_message.content:
            if block.type == "text":
                text_parts.append(block.text)

        return "\n".join(text_parts)

    def discover_companies(self, max_companies: int = 20) -> list[Company]:
        """
        Scopre le principali aziende nel mercato datacenter italiano
        usando web search.
        """
        system = """Sei un analista specializzato nel mercato datacenter italiano.
Il tuo compito è identificare le principali aziende che operano nel settore datacenter in Italia.
Devi restituire SOLO un JSON valido, senza testo aggiuntivo prima o dopo.
Usa sempre il web search per trovare informazioni aggiornate."""

        prompt = f"""Cerca e identifica le principali aziende che operano nel mercato datacenter in Italia.
Includi: operatori di colocation, cloud provider con datacenter in Italia, hyperscaler,
aziende di edge computing, operatori di campus energetici/HPC.

Cerca informazioni su: nome, descrizione, sedi in Italia, segmento di mercato,
tier datacenter, clienti chiave, anno di fondazione.

Restituisci un JSON con questa struttura (massimo {max_companies} aziende):
{{
  "companies": [
    {{
      "name": "Nome Azienda",
      "description": "Breve descrizione",
      "website": "https://...",
      "headquarters": "Paese/Città sede principale",
      "presence_italy": "Descrizione presenza in Italia",
      "tier": "Tier III" oppure null,
      "certifications": ["ISO 27001", "SOC2"],
      "founded_year": 2005,
      "employees_range": "500-2000",
      "market_segment": "Colocation / Cloud / Edge / HPC / Hyperscaler",
      "key_clients": ["Cliente1", "Cliente2"],
      "locations_italy": ["Milano", "Roma"]
    }}
  ]
}}

Ricerca in modo approfondito, includi sia player internazionali (AWS, Google, Microsoft, Equinix, etc.)
che aziende italiane (Aruba, BT Enia, Noovle, etc.) e player europei con presenza IT."""

        logger.info("Scoperta aziende datacenter in Italia...")
        response_text = self._stream_with_search(system, prompt, max_tokens=12000)

        # Parsing del JSON dalla risposta
        companies = []
        try:
            # Cerca il JSON nella risposta (potrebbe essere avvolto in markdown)
            json_text = self._extract_json(response_text)
            data = json.loads(json_text)
            raw_companies = data.get("companies", [])

            for c in raw_companies:
                companies.append(Company(
                    name=c.get("name", ""),
                    description=c.get("description", ""),
                    website=c.get("website"),
                    headquarters=c.get("headquarters"),
                    presence_italy=c.get("presence_italy"),
                    tier=c.get("tier"),
                    certifications=c.get("certifications", []),
                    founded_year=c.get("founded_year"),
                    employees_range=c.get("employees_range"),
                    market_segment=c.get("market_segment"),
                    key_clients=c.get("key_clients", []),
                    locations_italy=c.get("locations_italy", []),
                ))
            logger.info(f"Trovate {len(companies)} aziende")
        except (json.JSONDecodeError, KeyError) as e:
            logger.error(f"Errore parsing risposta aziende: {e}")
            logger.debug(f"Risposta raw: {response_text[:500]}")

        return companies

    def monitor_company(self, company: Company) -> CompanyActivity:
        """
        Monitora le attività recenti di una specifica azienda nel mercato IT.
        """
        system = """Sei un analista di intelligence competitiva specializzato nel mercato datacenter.
Analizza le notizie recenti e le attività di mercato delle aziende datacenter in Italia.
Restituisci SOLO un JSON valido, senza testo aggiuntivo prima o dopo.
Usa il web search per trovare notizie aggiornate degli ultimi 6-12 mesi."""

        prompt = f"""Analizza le attività recenti di "{company.name}" nel mercato datacenter italiano.

Cerca:
1. Notizie recenti (ultimi 6-12 mesi) su investimenti, espansioni, nuovi datacenter in Italia
2. Partnership e accordi commerciali significativi
3. Acquisizioni o fusioni
4. Nuovi clienti o contratti importanti
5. Strategie dichiarate per il mercato italiano
6. Problemi o sfide recenti
7. Posizione competitiva attuale in Italia

Restituisci un JSON con questa struttura:
{{
  "market_position": "Descrizione posizione attuale nel mercato IT",
  "recent_news": [
    {{
      "title": "Titolo notizia",
      "summary": "Riassunto",
      "date": "2025-01-15",
      "source": "Il Sole 24 Ore",
      "url": "https://...",
      "category": "Investimento / Espansione / Partnership / Acquisizione / Contratto",
      "relevance_italy": true
    }}
  ],
  "investments": ["Investimento 1 con dettagli"],
  "expansions": ["Espansione o nuovo datacenter"],
  "partnerships": ["Partnership significativa"],
  "strategic_focus": "Descrizione focus strategico attuale",
  "growth_signals": ["Segnale di crescita 1"],
  "challenges": ["Sfida identificata"],
  "italy_strategy": "Strategia specifica per mercato italiano",
  "overall_sentiment": "Positivo / Neutro / Negativo"
}}"""

        logger.info(f"Monitoraggio attività: {company.name}...")
        response_text = self._stream_with_search(system, prompt, max_tokens=6000)

        activity = CompanyActivity(
            company_name=company.name,
            analysis_date=datetime.now().isoformat(),
        )

        try:
            json_text = self._extract_json(response_text)
            data = json.loads(json_text)

            activity.market_position = data.get("market_position")
            activity.investments = data.get("investments", [])
            activity.expansions = data.get("expansions", [])
            activity.partnerships = data.get("partnerships", [])
            activity.strategic_focus = data.get("strategic_focus")
            activity.growth_signals = data.get("growth_signals", [])
            activity.challenges = data.get("challenges", [])
            activity.italy_strategy = data.get("italy_strategy")
            activity.overall_sentiment = data.get("overall_sentiment")

            for news_data in data.get("recent_news", []):
                activity.recent_news.append(NewsItem(
                    title=news_data.get("title", ""),
                    summary=news_data.get("summary", ""),
                    date=news_data.get("date"),
                    source=news_data.get("source"),
                    url=news_data.get("url"),
                    category=news_data.get("category"),
                    relevance_italy=news_data.get("relevance_italy", True),
                ))

        except (json.JSONDecodeError, KeyError) as e:
            logger.error(f"Errore parsing attività {company.name}: {e}")
            logger.debug(f"Risposta raw: {response_text[:500]}")

        return activity

    def analyze_market_trends(
        self, companies: list[Company], activities: list[CompanyActivity]
    ) -> tuple[list[MarketTrend], str, str]:
        """
        Analizza i trend di mercato e genera executive summary e outlook.
        Restituisce (trends, executive_summary, outlook).
        """
        # Prepara un riassunto delle aziende e attività per Claude
        companies_summary = []
        for c in companies:
            companies_summary.append(
                f"- {c.name}: {c.market_segment}, sedi IT: {', '.join(c.locations_italy) or 'n/d'}"
            )

        activities_summary = []
        for a in activities:
            if a.investments or a.expansions or a.partnerships:
                activities_summary.append(
                    f"- {a.company_name}: "
                    f"investimenti={len(a.investments)}, "
                    f"espansioni={len(a.expansions)}, "
                    f"sentiment={a.overall_sentiment or 'n/d'}"
                )

        system = """Sei un analista senior del mercato datacenter europeo specializzato in Italia.
Sintetizza le informazioni disponibili in trend di mercato e prospettive.
Restituisci SOLO un JSON valido."""

        prompt = f"""Sulla base delle seguenti aziende e attività nel mercato datacenter italiano,
analizza i trend principali e genera un executive summary.

AZIENDE IDENTIFICATE ({len(companies)}):
{chr(10).join(companies_summary[:15])}

ATTIVITÀ RECENTI:
{chr(10).join(activities_summary[:10])}

Genera un JSON con:
{{
  "executive_summary": "Paragrafo di 150-200 parole sul mercato datacenter italiano",
  "market_trends": [
    {{
      "trend_name": "Nome trend",
      "description": "Descrizione del trend",
      "impact": "Alto / Medio / Basso",
      "companies_involved": ["Azienda1", "Azienda2"]
    }}
  ],
  "top_investments": [
    "Descrizione investimento significativo 1",
    "Descrizione investimento significativo 2"
  ],
  "key_players": ["Azienda più attiva 1", "Azienda più attiva 2"],
  "market_size_notes": "Note sulla dimensione del mercato",
  "outlook": "Prospettive di mercato per i prossimi 12-18 mesi"
}}"""

        logger.info("Analisi trend di mercato...")
        response_text = self._stream_with_search(system, prompt, max_tokens=8000)

        trends = []
        executive_summary = "Report generato con Claude AI."
        outlook = ""
        top_investments = []
        key_players = []
        market_size_notes = None

        try:
            json_text = self._extract_json(response_text)
            data = json.loads(json_text)

            executive_summary = data.get("executive_summary", executive_summary)
            outlook = data.get("outlook", "")
            top_investments = data.get("top_investments", [])
            key_players = data.get("key_players", [])
            market_size_notes = data.get("market_size_notes")

            for t in data.get("market_trends", []):
                trends.append(MarketTrend(
                    trend_name=t.get("trend_name", ""),
                    description=t.get("description", ""),
                    impact=t.get("impact", "Medio"),
                    companies_involved=t.get("companies_involved", []),
                ))

        except (json.JSONDecodeError, KeyError) as e:
            logger.error(f"Errore parsing trend di mercato: {e}")

        return trends, executive_summary, outlook, top_investments, key_players, market_size_notes

    def run(
        self,
        max_companies: int = 15,
        monitor_top_n: int = 10,
        period: Optional[str] = None,
    ) -> MarketReport:
        """
        Esegue il ciclo completo di monitoraggio:
        1. Scopre le aziende nel mercato IT
        2. Monitora le attività delle top N aziende
        3. Analizza trend e genera report

        Args:
            max_companies: Numero massimo di aziende da scoprire
            monitor_top_n: Quante aziende monitorare in dettaglio
            period: Periodo del report (es: "Marzo 2025"), default: mese corrente

        Returns:
            MarketReport completo
        """
        report = MarketReport.create_new(period)
        print(f"\n{'='*60}")
        print(f"DATACENTER MONITOR - Mercato Italia")
        print(f"Report: {report.report_period}")
        print(f"{'='*60}\n")

        # Step 1: Scopri aziende
        print(f"[1/3] Scoperta aziende nel mercato datacenter IT...")
        companies = self.discover_companies(max_companies=max_companies)
        report.companies = companies
        print(f"      -> {len(companies)} aziende identificate")

        if not companies:
            logger.warning("Nessuna azienda trovata, report parziale")
            return report

        # Step 2: Monitora attività delle top N aziende
        to_monitor = companies[:monitor_top_n]
        print(f"\n[2/3] Monitoraggio attività di {len(to_monitor)} aziende...")
        activities = []
        for i, company in enumerate(to_monitor, 1):
            print(f"      [{i}/{len(to_monitor)}] {company.name}...")
            activity = self.monitor_company(company)
            activities.append(activity)
            news_count = len(activity.recent_news)
            sentiment = activity.overall_sentiment or "N/D"
            print(f"             -> {news_count} notizie, sentiment: {sentiment}")

        report.activities = activities

        # Step 3: Analisi trend e summary
        print(f"\n[3/3] Analisi trend di mercato e generazione report...")
        result = self.analyze_market_trends(companies, activities)
        trends, executive_summary, outlook, top_investments, key_players, market_size_notes = result

        report.market_trends = trends
        report.executive_summary = executive_summary
        report.outlook = outlook
        report.top_investments = top_investments
        report.key_players = key_players
        report.market_size_notes = market_size_notes

        print(f"\n{'='*60}")
        print(f"Report completato!")
        print(f"  Aziende: {len(report.companies)}")
        print(f"  Attivita' monitorate: {len(report.activities)}")
        print(f"  Trend identificati: {len(report.market_trends)}")
        print(f"{'='*60}\n")

        return report

    @staticmethod
    def _extract_json(text: str) -> str:
        """Estrae il JSON da una risposta che potrebbe contenere markdown."""
        text = text.strip()

        # Rimuovi blocchi markdown ```json ... ```
        if "```json" in text:
            start = text.index("```json") + 7
            end = text.rindex("```")
            return text[start:end].strip()
        if "```" in text:
            start = text.index("```") + 3
            end = text.rindex("```")
            return text[start:end].strip()

        # Cerca il primo { e l'ultimo } per estrarre JSON
        first_brace = text.find("{")
        last_brace = text.rfind("}")
        if first_brace != -1 and last_brace != -1:
            return text[first_brace:last_brace + 1]

        return text
