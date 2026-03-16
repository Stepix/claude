"""
Esempio d'uso del Datacenter Monitor Agent.

Prima di eseguire, imposta la tua API key:
    export ANTHROPIC_API_KEY='sk-ant-...'

Poi esegui:
    python examples/datacenter_monitor_example.py
"""

import os
import sys

# Aggiungi src al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from datacenter_monitor import DatacenterMonitorAgent
from datacenter_monitor.report import save_report, print_summary


def esempio_completo():
    """Esempio completo: scoperta + monitoraggio + report."""
    print("=== Datacenter Monitor - Esempio Completo ===\n")

    agent = DatacenterMonitorAgent(verbose=True)

    # Esegui il monitoring completo
    report = agent.run(
        max_companies=15,   # Cerca fino a 15 aziende
        monitor_top_n=5,    # Monitora in dettaglio le top 5
        period="Marzo 2025",
    )

    # Stampa sommario a console
    print_summary(report)

    # Salva tutti i formati
    files = save_report(report, output_dir="output/datacenter")

    print("\nFile generati:")
    for fmt, path in files.items():
        print(f"  {fmt}: {path}")

    return report


def esempio_solo_discovery():
    """Esempio: solo scoperta aziende senza monitoraggio dettagliato."""
    print("=== Datacenter Monitor - Solo Discovery ===\n")

    agent = DatacenterMonitorAgent()

    # Scopri solo le aziende
    companies = agent.discover_companies(max_companies=20)

    print(f"\nTrovate {len(companies)} aziende nel mercato datacenter italiano:\n")
    for i, company in enumerate(companies, 1):
        segment = f"[{company.market_segment}]" if company.market_segment else ""
        locations = f" - Sedi IT: {', '.join(company.locations_italy)}" if company.locations_italy else ""
        print(f"  {i:2d}. {company.name} {segment}{locations}")

    return companies


def esempio_monitor_singola():
    """Esempio: monitora una singola azienda."""
    from datacenter_monitor.models import Company

    print("=== Datacenter Monitor - Singola Azienda ===\n")

    agent = DatacenterMonitorAgent()

    # Crea un oggetto Company manualmente
    company = Company(
        name="Equinix",
        description="Operatore globale di datacenter e interconnessione",
        market_segment="Colocation",
        locations_italy=["Milano"],
    )

    print(f"Monitoraggio attività di: {company.name}\n")
    activity = agent.monitor_company(company)

    print(f"Posizione di mercato: {activity.market_position}\n")
    print(f"Sentiment: {activity.overall_sentiment}")
    print(f"Notizie recenti: {len(activity.recent_news)}")
    for news in activity.recent_news:
        print(f"  • [{news.date or 'N/D'}] {news.title}")

    if activity.italy_strategy:
        print(f"\nStrategia Italia: {activity.italy_strategy}")

    return activity


if __name__ == "__main__":
    # Scegli quale esempio eseguire
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode",
        choices=["full", "discovery", "single"],
        default="full",
        help="Modalità di esecuzione (default: full)",
    )
    args = parser.parse_args()

    if args.mode == "full":
        esempio_completo()
    elif args.mode == "discovery":
        esempio_solo_discovery()
    elif args.mode == "single":
        esempio_monitor_singola()
