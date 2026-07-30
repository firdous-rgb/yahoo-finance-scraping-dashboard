"""
Management command: scrape
--------------------------
Triggers the full scraper pipeline for a single ticker symbol.

Usage
-----
    python manage.py scrape <SYMBOL>
    python manage.py scrape AAPL
    python manage.py scrape INFY.NS
"""

import sys

from django.core.management.base import BaseCommand, CommandError

from apps.scraper.exceptions import InvalidTickerError
from apps.scraper.pipeline import run_scrape


class Command(BaseCommand):
    help = "Scrape Yahoo Finance data for the given ticker symbol and persist to the database."

    def add_arguments(self, parser):
        parser.add_argument(
            "symbol",
            type=str,
            help="Ticker symbol to scrape (e.g. AAPL, TSLA, INFY.NS).",
        )

    def handle(self, *args, **options):
        symbol: str = options["symbol"].strip().upper()

        self.stdout.write(f"\n[scrape] Starting pipeline for: {symbol}")
        self.stdout.write("-" * 50)

        try:
            result = run_scrape(symbol)

        except InvalidTickerError as exc:
            self.stderr.write(
                self.style.ERROR(f"\n[ERROR] Invalid ticker '{symbol}':")
            )
            self.stderr.write(f"  {exc}")
            self.stdout.write(
                "\nA FAILED ScrapeLog has been written for this run."
            )
            sys.exit(1)

        except Exception as exc:
            raise CommandError(
                f"Unexpected error while scraping '{symbol}': {exc}"
            ) from exc

        # ------------------------------------------------------------------
        # Print execution summary
        # ------------------------------------------------------------------
        status = result["status"]
        records = result["records_affected"]
        steps = result["steps"]
        error_msg = result.get("error_message")

        self.stdout.write("\n[scrape] Result")
        self.stdout.write("-" * 50)
        self.stdout.write(f"  Symbol          : {symbol}")
        self.stdout.write(f"  Status          : {status}")
        self.stdout.write(f"  Records saved   : {records}")
        self.stdout.write(
            f"  Steps           : "
            f"summary={steps['summary']} | "
            f"history={steps['history']} | "
            f"news={steps['news']}"
        )
        if error_msg:
            self.stdout.write(f"  Errors          : {error_msg}")

        self.stdout.write("-" * 50)

        if status == "SUCCESS":
            self.stdout.write(
                self.style.SUCCESS(f"[OK] Scrape completed successfully for {symbol}\n")
            )
        elif status == "PARTIAL":
            self.stdout.write(
                self.style.WARNING(
                    f"[PARTIAL] Scrape partially completed for {symbol} "
                    f"(some steps failed — see errors above)\n"
                )
            )
        else:
            self.stdout.write(
                self.style.ERROR(f"[FAILED] Scrape failed for {symbol}\n")
            )
            sys.exit(1)
