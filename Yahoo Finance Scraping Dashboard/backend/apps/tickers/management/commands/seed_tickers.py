"""Management command: seed_tickers

Loads initial ticker symbols from fixtures/tickers.json.
Existing symbols are left untouched (get_or_create semantics).

Usage:
    python manage.py seed_tickers
    python manage.py seed_tickers --fixture path/to/custom.json
"""

import json
import time
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.scraper.pipeline import run_scrape
from apps.tickers.models import Ticker


class Command(BaseCommand):
    help = "Seed the database with initial ticker symbols from fixtures/tickers.json."

    def add_arguments(self, parser):
        parser.add_argument(
            "--fixture",
            type=str,
            default=None,
            help="Path to a JSON fixture file (defaults to fixtures/tickers.json next to manage.py).",
        )

    def handle(self, *args, **options):
        fixture_path = options.get("fixture")

        if fixture_path is None:
            # Default: <manage.py dir>/fixtures/tickers.json
            base_dir = Path(__file__).resolve().parents[4]  # backend/
            fixture_path = base_dir / "fixtures" / "tickers.json"

        fixture_path = Path(fixture_path)

        if not fixture_path.exists():
            raise CommandError(f"Fixture file not found: {fixture_path}")

        with open(fixture_path, encoding="utf-8") as fh:
            try:
                data = json.load(fh)
            except json.JSONDecodeError as exc:
                raise CommandError(f"Invalid JSON in fixture file: {exc}") from exc

        created_count = 0
        skipped_count = 0
        scraped_success_count = 0
        scraped_failed_count = 0

        for entry in data:
            symbol = entry.get("symbol", "").strip().upper()
            company_name = entry.get("company_name", "").strip()

            if not symbol:
                self.stderr.write(self.style.WARNING(f"Skipping entry with no symbol: {entry}"))
                continue

            ticker, created = Ticker.objects.get_or_create(
                symbol=symbol,
                defaults={"company_name": company_name},
            )

            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f"  [OK] Created  {symbol} - {company_name}"))
            else:
                skipped_count += 1
                self.stdout.write(f"  [--] Skipped  {symbol} (already exists)")

            if not ticker.quotes.exists():
                self.stdout.write(f"  [*] Scraping data for {symbol}...")
                try:
                    run_scrape(symbol)
                    scraped_success_count += 1
                    self.stdout.write(self.style.SUCCESS(f"  [OK] Successfully scraped {symbol}"))
                except Exception as exc:
                    scraped_failed_count += 1
                    self.stderr.write(self.style.WARNING(f"  [!!] Failed to scrape {symbol}: {exc}"))
                
                delay = getattr(settings, "SCRAPE_REQUEST_DELAY", 1)
                time.sleep(delay)

        self.stdout.write(
            self.style.SUCCESS(
                f"\nDone. Created: {created_count} | Skipped (already existed): {skipped_count}\n"
                f"Scraping -> Success: {scraped_success_count} | Failed: {scraped_failed_count}"
            )
        )
