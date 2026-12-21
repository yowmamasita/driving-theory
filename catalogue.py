"""Shared helpers for both scrapers: the intro line of a question page and the
list of questions taken out of the official catalogue.

clickclickdrive.de keeps serving questions after they leave the catalogue, so
a fresh scrape brings them back. retired_questions.json records each removal
with its date and the page that states it, and the exports drop those ids.
"""
import json
import re
from pathlib import Path

RETIRED_FILE = Path(__file__).resolve().parent / "retired_questions.json"


def question_intro(soup) -> str:
    """The sentence the options complete, e.g. "Der Junge auf dem Fahrrad wird".

    clickclickdrive puts it in a <p> between the title and the options and
    brackets the part that changes between variants ("[Der Junge] auf ...").
    Raises ValueError for a page that is not a question, so an error page is
    never read as a question without an intro.
    """
    title = soup.select_one('div.questionContainer > h2.title')
    if title is None:
        raise ValueError("not a question page")
    parts = []
    for el in title.find_next_siblings():
        if 'options' in (el.get('class') or []):
            break
        if el.name == 'p':
            text = re.sub(r'\s+', ' ', el.get_text(' ', strip=True)).strip()
            text = re.sub(r'\[([^\]]*)\]', r'\1', text)
            if text:
                parts.append(text)
    return ' '.join(parts)


def retired_ids(path: Path = RETIRED_FILE) -> set:
    return {entry['question_id'] for entry in json.loads(path.read_text(encoding='utf-8'))}


def drop_retired(items, path: Path = RETIRED_FILE):
    retired = retired_ids(path)
    return [item for item in items if item['question_id'] not in retired]
