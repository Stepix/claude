"""
CLI per il Datacenter Monitor Agent.

Utilizzo:
    python -m datacenter_monitor.cli [opzioni]
    python -m datacenter_monitor.cli --help
"""

import argparse
import os
import sys
import logging


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="datacenter-monitor",
        description="Agent per il monitoraggio del mercato datacenter in Italia",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Esempi:
  # Run completo con valori default
  python -m datacenter_monitor.cli

  # Scopri fino a 25 aziende, monitora le top 8
  python -m datacenter_monitor.cli --max-companies 25 --monitor-top 8

  # Solo scoperta aziende (senza monitoraggio dettagliato)
  python -m datacenter_monitor.cli --discover-only

  # Output in directory specifica
  python -m datacenter_monitor.cli --output ./reports/datacenter

  # Periodo personalizzato
  python -m datacenter_monitor.cli --period "Q1 2025"

  # Modalità verbosa
  python -m datacenter_monitor.cli --verbose
        """,
    )

    parser.add_argument(
        "--max-companies",
        type=int,
        default=20,
        metavar="N",
        help="Numero massimo di aziende da scoprire (default: 20)",
    )
    parser.add_argument(
        "--monitor-top",
        type=int,
        default=10,
        metavar="N",
        help="Quante aziende monitorare in dettaglio (default: 10)",
    )
    parser.add_argument(
        "--discover-only",
        action="store_true",
        help="Esegui solo la scoperta aziende, senza monitoraggio dettagliato",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output/datacenter",
        metavar="DIR",
        help="Directory di output per i report (default: output/datacenter)",
    )
    parser.add_argument(
        "--period",
        type=str,
        default=None,
        metavar="PERIODO",
        help="Periodo del report (es: 'Q1 2025', 'Marzo 2025'). Default: mese corrente",
    )
    parser.add_argument(
        "--api-key",
        type=str,
        default=None,
        metavar="KEY",
        help="Anthropic API key (default: usa variabile ANTHROPIC_API_KEY)",
    )
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Non salvare i file di output, stampa solo il sommario",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Output dettagliato del processo",
    )

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.verbose:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(message)s",
        )

    # Verifica API key
    api_key = args.api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print(
            "ERRORE: Anthropic API key non trovata.\n"
            "Imposta la variabile ANTHROPIC_API_KEY oppure usa --api-key.\n"
            "  export ANTHROPIC_API_KEY='sk-ant-...'"
        )
        sys.exit(1)

    # Import qui per evitare errori se anthropic non è installato
    try:
        from .agent import DatacenterMonitorAgent
        from .report import save_report, print_summary
    except ImportError as e:
        print(f"ERRORE: Dipendenze mancanti: {e}")
        print("Installa le dipendenze con: pip install anthropic")
        sys.exit(1)

    # Configurazione
    monitor_top = 0 if args.discover_only else args.monitor_top
    if args.discover_only:
        print("Modalita': Solo scoperta aziende")
    else:
        print(f"Configurazione: max_companies={args.max_companies}, monitor_top={monitor_top}")

    # Esecuzione
    agent = DatacenterMonitorAgent(api_key=api_key, verbose=args.verbose)

    try:
        report = agent.run(
            max_companies=args.max_companies,
            monitor_top_n=monitor_top,
            period=args.period,
        )

        # Stampa sommario
        print_summary(report)

        # Salva file
        if not args.no_save:
            save_report(report, output_dir=args.output)

    except KeyboardInterrupt:
        print("\n\nInterrotto dall'utente.")
        sys.exit(0)
    except Exception as e:
        print(f"\nERRORE durante l'esecuzione: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
