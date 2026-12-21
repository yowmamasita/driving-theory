"""Scraper output and published data checks for question intros (#3) and
questions removed from the official catalogue (#2).

Run with the scraper dependencies: uv run python -m unittest test_catalogue
"""
import json
import unittest
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
FIXTURES = ROOT / "fixtures"
BANKS = [
    "driving_theory_questions.json",
    "driving_theory_questions_de.json",
    "driving_theory_questions_b.json",
    "driving_theory_questions_de_b.json",
]


def scrape_fixture(scraper_cls, fixture):
    """Run the real page parser on a saved clickclickdrive page, offline."""
    scraper = scraper_cls()
    soup = BeautifulSoup((FIXTURES / fixture).read_bytes(), 'lxml')
    scraper.fetch_page = lambda url: soup
    scraper.download_image = lambda url, qid: None
    scraper.download_video = lambda url, qid: None
    theme = {'number': '', 'name': ''}
    return scraper.scrape_question_details('https://example.invalid', theme, theme, '1.1.02-038-M')


class QuestionIntroTests(unittest.TestCase):
    def test_german_page_keeps_the_intro(self):
        from scraper_de import DrivingTheoryScraperDE
        item = scrape_fixture(DrivingTheoryScraperDE, "1.1.02-038-M.de.html")
        self.assertEqual(item['question_text'], "Mit welchen Gefahren müssen Sie rechnen?")
        self.assertEqual(item['question_intro'], "Der Junge auf dem Fahrrad wird")
        self.assertEqual([o['text'] for o in item['options']][0], "- auf die Fahrbahn fahren")

    def test_english_page_keeps_the_intro(self):
        from scraper import DrivingTheoryScraper
        item = scrape_fixture(DrivingTheoryScraper, "1.1.02-038-M.en.html")
        self.assertEqual(item['question_intro'], "The boy on the bicycle will")

    def test_published_questions_with_fragment_options_have_their_intro(self):
        # Options such as "- auf die Fahrbahn fahren" only make sense after the intro.
        # The English page of 2.7.01-150 lacks the intro its German page has ("Der Pkw kann").
        for bank in BANKS:
            for q in json.loads((ROOT / bank).read_text(encoding='utf-8')):
                if q['question_id'] == '2.7.01-150':
                    continue
                if q['options'] and all(o['text'].startswith('- ') for o in q['options']):
                    with self.subTest(bank=bank, question=q['question_id']):
                        self.assertTrue(q.get('question_intro'))

    def test_only_paragraphs_between_title_and_options_count(self):
        from catalogue import question_intro
        page = (FIXTURES / "1.1.02-038-M.de.html").read_text(encoding='utf-8')
        noisy = page.replace('<div class="image">', '<div class="image"><p>Anzeige</p>', 1)
        noisy = noisy.replace('<h3 id="correct"', '<p>Teilen</p><h3 id="correct"', 1)
        self.assertEqual(noisy.count('<p>Anzeige</p>') + noisy.count('<p>Teilen</p>'), 2)
        self.assertEqual(question_intro(BeautifulSoup(noisy, 'lxml')), "Der Junge auf dem Fahrrad wird")

    def test_an_error_page_is_not_a_question_without_intro(self):
        from catalogue import question_intro
        with self.assertRaises(ValueError):
            question_intro(BeautifulSoup("<html><body><h1>502 Bad Gateway</h1></body></html>", 'lxml'))

    def test_bot_shows_the_intro_under_the_question(self):
        import tempfile
        from src.utils.question_loader import QuestionLoader
        from scraper import DrivingTheoryScraper
        item = scrape_fixture(DrivingTheoryScraper, "1.1.02-038-M.en.html")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bank.json"
            path.write_text(json.dumps([item]), encoding='utf-8')
            [question] = QuestionLoader(Path(tmp))._load_questions_sync(path)
        self.assertEqual(question['question_text'], "What risks must you be aware of?\nThe boy on the bicycle will …")


class RetiredQuestionTests(unittest.TestCase):
    def test_retired_list_is_well_formed(self):
        entries = json.loads((ROOT / "retired_questions.json").read_text(encoding='utf-8'))
        ids = [e['question_id'] for e in entries]
        self.assertEqual(len(ids), len(set(ids)))
        for entry in entries:
            with self.subTest(question=entry['question_id']):
                self.assertRegex(entry['removed'], r'^\d{4}-\d{2}-\d{2}$')
                self.assertTrue(entry['sources'])
        for reported in ("1.1.01-104", "1.1.02-038-M"):  # issues #2 and #3
            self.assertIn(reported, ids)

    def test_exports_leave_out_retired_questions(self):
        import os
        import tempfile
        import scraper
        item = scrape_fixture(scraper.DrivingTheoryScraper, "1.1.02-038-M.en.html")
        kept = dict(item, question_id="1.1.02-039-M", question_number="1.1.02-039-M", licenses=["Basic material"])
        retired = dict(item, question_id="1.1.02-038-M", licenses=["Basic material"])
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)
            try:
                s = scraper.DrivingTheoryScraper()
                s.data = [retired, kept]
                scraper.export_all(s)
                for name in ("driving_theory_questions", "driving_theory_questions_b"):
                    ids = [q['question_id'] for q in json.loads(Path(name + ".json").read_text(encoding='utf-8'))]
                    self.assertEqual(ids, ["1.1.02-039-M"], name)
                    for ext in (".csv", ".md"):
                        self.assertNotIn("1.1.02-038-M", Path(name + ext).read_text(encoding='utf-8'), name + ext)
            finally:
                os.chdir(cwd)

    def test_published_banks_leave_out_retired_questions(self):
        from catalogue import retired_ids
        retired = retired_ids()
        for bank in BANKS:
            with self.subTest(bank=bank):
                published = {q['question_id'] for q in json.loads((ROOT / bank).read_text(encoding='utf-8'))}
                self.assertEqual(published & retired, set())

    def test_both_languages_hold_the_same_questions(self):
        for en, de in (BANKS[0:2], BANKS[2:4]):
            with self.subTest(bank=en):
                ids = lambda f: [q['question_id'] for q in json.loads((ROOT / f).read_text(encoding='utf-8'))]
                self.assertEqual(ids(en), ids(de))


if __name__ == "__main__":
    unittest.main()
