#!/usr/bin/env python3
"""Fill question_intro in the published banks without a full rescrape, and drop
retired questions. Fetches each question's clickclickdrive page once and keeps
the answers in a cache file, so an interrupted run resumes.

    uv run python refresh_intros.py [--cache intros.json]
"""
import argparse
import json
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

import scraper
import scraper_de
from catalogue import drop_retired, question_intro

BANKS = [(scraper.DrivingTheoryScraper, scraper, "driving_theory_questions.json"),
         (scraper_de.DrivingTheoryScraperDE, scraper_de, "driving_theory_questions_de.json")]


def fetch(session, url):
    """The intro on a question page, retrying failures and pages that are not a question"""
    for attempt in range(3):
        try:
            response = session.get(url, timeout=30)
            response.raise_for_status()
            time.sleep(0.3)
            return question_intro(BeautifulSoup(response.content, "lxml"))
        except (requests.RequestException, ValueError) as error:
            print(f"retry {url}: {error}", flush=True)
            time.sleep(5 * (attempt + 1))
    raise SystemExit(f"Could not fetch {url}; rerun to resume")


def save(path, cache):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cache", type=Path, default=Path("intros.json"))
    args = parser.parse_args()
    cache = json.loads(args.cache.read_text(encoding="utf-8")) if args.cache.exists() else {}
    for cls, module, bank in BANKS:
        s = cls()
        s.data = drop_retired(json.loads(Path(bank).read_text(encoding="utf-8")))
        for i, item in enumerate(s.data):
            url = item["url"]
            if url not in cache:
                cache[url] = fetch(s.session, url)
                if i % 50 == 0:
                    save(args.cache, cache)
                    print(bank, i, len(s.data), flush=True)
            # same key order as a fresh scrape: the intro follows the question text
            s.data[i] = {k: v for k, v in item.items() if k != "question_intro"}
            fields = list(s.data[i].items())
            at = [k for k, _ in fields].index("question_text") + 1
            s.data[i] = dict(fields[:at] + [("question_intro", cache[url])] + fields[at:])
        save(args.cache, cache)
        module.export_all(s)


if __name__ == "__main__":
    main()
