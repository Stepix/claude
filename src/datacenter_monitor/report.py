"""
Generazione e salvataggio dei report del mercato datacenter.
Supporta output in JSON, CSV e testo formattato.
"""

import csv
import json
import logging
from datetime import datetime
from pathlib import Path

from .models import MarketReport

logger = logging.getLogger(__name__)


def save_report(report: MarketReport, output_dir: str = "output/datacenter") -> dict[str, Path]:
    """
    Salva il report in tutti i formati disponibili.

    Args:
        report: Il MarketReport da salvare
        output_dir: Directory di output

    Returns:
        Dict con i percorsi dei file salvati {formato: path}
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    period_slug = report.report_period.replace(" ", "_").replace("/", "-")
    base_name = f"datacenter_report_{period_slug}_{timestamp}"

    saved_files = {}

    # JSON completo
    json_path = output_path / f"{base_name}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        f.write(report.to_json())
    saved_files["json"] = json_path
    logger.info(f"Report JSON salvato: {json_path}")

    # CSV aziende
    csv_companies_path = output_path / f"{base_name}_companies.csv"
    _save_companies_csv(report, csv_companies_path)
    saved_files["csv_companies"] = csv_companies_path

    # CSV notizie
    csv_news_path = output_path / f"{base_name}_news.csv"
    _save_news_csv(report, csv_news_path)
    saved_files["csv_news"] = csv_news_path

    # Report testuale formattato
    txt_path = output_path / f"{base_name}.txt"
    _save_text_report(report, txt_path)
    saved_files["txt"] = txt_path

    print(f"\nFile salvati in '{output_dir}':")
    for fmt, path in saved_files.items():
        print(f"  [{fmt.upper()}] {path.name}")

    return saved_files


def _save_companies_csv(report: MarketReport, path: Path) -> None:
    """Salva la lista aziende in CSV."""
    if not report.companies:
        return

    fieldnames = [
        "name", "market_segment", "headquarters", "locations_italy",
        "tier", "presence_italy", "founded_year", "employees_range",
        "website", "certifications", "key_clients", "description",
    ]

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for company in report.companies:
            writer.writerow({
                "name": company.name,
                "market_segment": company.market_segment or "",
                "headquarters": company.headquarters or "",
                "locations_italy": ", ".join(company.locations_italy),
                "tier": company.tier or "",
                "presence_italy": company.presence_italy or "",
                "founded_year": company.founded_year or "",
                "employees_range": company.employees_range or "",
                "website": company.website or "",
                "certifications": ", ".join(company.certifications),
                "key_clients": ", ".join(company.key_clients),
                "description": company.description,
            })
    logger.info(f"CSV aziende salvato: {path}")


def _save_news_csv(report: MarketReport, path: Path) -> None:
    """Salva tutte le notizie raccolte in CSV."""
    all_news = []
    for activity in report.activities:
        for news in activity.recent_news:
            all_news.append({
                "company": activity.company_name,
                "title": news.title,
                "summary": news.summary,
                "date": news.date or "",
                "source": news.source or "",
                "url": news.url or "",
                "category": news.category or "",
                "relevance_italy": "Si" if news.relevance_italy else "No",
            })

    if not all_news:
        return

    fieldnames = ["company", "date", "category", "title", "summary", "source", "url", "relevance_italy"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        # Ordina per data (decrescente) e azienda
        all_news.sort(key=lambda x: (x["date"] or "0000", x["company"]), reverse=True)
        writer.writerows(all_news)
    logger.info(f"CSV notizie salvato: {path}")


def _save_text_report(report: MarketReport, path: Path) -> None:
    """Salva un report testuale leggibile."""
    lines = []

    lines.append("=" * 70)
    lines.append(f"REPORT MERCATO DATACENTER ITALIA - {report.report_period.upper()}")
    lines.append(f"Generato: {report.generated_at[:19].replace('T', ' ')}")
    lines.append("=" * 70)

    # Executive Summary
    if report.executive_summary:
        lines.append("\nEXECUTIVE SUMMARY")
        lines.append("-" * 40)
        lines.append(report.executive_summary)

    # Key Players
    if report.key_players:
        lines.append("\nPLAYER PIU' ATTIVI")
        lines.append("-" * 40)
        for i, player in enumerate(report.key_players, 1):
            lines.append(f"  {i}. {player}")

    # Top Investments
    if report.top_investments:
        lines.append("\nINVESTIMENTI PRINCIPALI")
        lines.append("-" * 40)
        for inv in report.top_investments:
            lines.append(f"  • {inv}")

    # Market Trends
    if report.market_trends:
        lines.append("\nTREND DI MERCATO")
        lines.append("-" * 40)
        for trend in report.market_trends:
            lines.append(f"\n  [{trend.impact.upper()}] {trend.trend_name}")
            lines.append(f"  {trend.description}")
            if trend.companies_involved:
                lines.append(f"  Aziende coinvolte: {', '.join(trend.companies_involved)}")

    # Market Size
    if report.market_size_notes:
        lines.append("\nDIMENSIONE MERCATO")
        lines.append("-" * 40)
        lines.append(report.market_size_notes)

    # Aziende
    lines.append(f"\nAZIENDE IDENTIFICATE ({len(report.companies)})")
    lines.append("-" * 40)
    for company in report.companies:
        lines.append(f"\n  {company.name}")
        if company.market_segment:
            lines.append(f"    Segmento: {company.market_segment}")
        if company.headquarters:
            lines.append(f"    HQ: {company.headquarters}")
        if company.locations_italy:
            lines.append(f"    Sedi IT: {', '.join(company.locations_italy)}")
        if company.tier:
            lines.append(f"    Tier: {company.tier}")

    # Attività monitorate
    if report.activities:
        lines.append(f"\nATTIVITA' MONITORATE ({len(report.activities)})")
        lines.append("-" * 40)
        for activity in report.activities:
            lines.append(f"\n  {activity.company_name}")
            lines.append(f"    Sentiment: {activity.overall_sentiment or 'N/D'}")
            if activity.market_position:
                lines.append(f"    Posizione: {activity.market_position[:120]}...")
            if activity.italy_strategy:
                lines.append(f"    Strategia IT: {activity.italy_strategy[:120]}...")
            if activity.recent_news:
                lines.append(f"    Notizie recenti ({len(activity.recent_news)}):")
                for news in activity.recent_news[:3]:  # Max 3 notizie per azienda
                    date_str = f"[{news.date}] " if news.date else ""
                    lines.append(f"      • {date_str}{news.title}")
            if activity.investments:
                lines.append(f"    Investimenti: {'; '.join(activity.investments[:2])}")
            if activity.expansions:
                lines.append(f"    Espansioni: {'; '.join(activity.expansions[:2])}")

    # Outlook
    if report.outlook:
        lines.append("\nOUTLOOK")
        lines.append("-" * 40)
        lines.append(report.outlook)

    lines.append("\n" + "=" * 70)

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    logger.info(f"Report testuale salvato: {path}")


def print_summary(report: MarketReport) -> None:
    """Stampa un riassunto del report a console."""
    print("\n" + "=" * 60)
    print(f"SOMMARIO - Mercato Datacenter Italia {report.report_period}")
    print("=" * 60)

    if report.executive_summary:
        print(f"\n{report.executive_summary}\n")

    if report.key_players:
        print(f"Player piu' attivi: {', '.join(report.key_players[:5])}")

    if report.market_trends:
        print(f"\nTrend principali ({len(report.market_trends)}):")
        for trend in report.market_trends[:5]:
            print(f"  [{trend.impact}] {trend.trend_name}")

    if report.outlook:
        print(f"\nOutlook: {report.outlook[:200]}...")

    print(f"\nAziende monitorate: {len(report.companies)}")
    print(f"Notizie raccolte: {sum(len(a.recent_news) for a in report.activities)}")
