# driving-theory

All of TÜV and DEKRA German driving theory exam questions and answers in English

## Question Banks

- [English Questions](./driving_theory_questions.md) - Complete set of driving theory questions in English
- [German Questions](./driving_theory_questions_de.md) - Complete set of driving theory questions in German (Deutsch)
- [English Questions, class B only](./driving_theory_questions_b.md) - The 1205 questions in the car (class B) pool
- [German Questions, class B only](./driving_theory_questions_de_b.md) - Same pool in German

Some questions end in a sentence the answers complete, such as "Der Junge auf dem Fahrrad wird" followed by "- auf die Fahrbahn fahren". That sentence is in the `question_intro` field, empty when a question has none.

Every question has a `licenses` field with the classes it belongs to, as listed on clickclickdrive.de (for example `["A", "A1", "A2", "B", "A80"]`). The class B files hold every part 1 question (ids `1.x`, the Grundstoff asked in every class) plus the part 2 questions tagged `B`.

## Filter by licence class

Run these commands from the repository folder with Python 3.8 or newer.
The filter uses the included JSON files and needs no additional packages.

```sh
# List all 17 classes and the number of questions for each
python3 filter_questions.py --list

# Save English motorcycle questions, including the common material
python3 filter_questions.py A2 > questions_a2.json

# Save German questions for class C1
python3 filter_questions.py C1 --bank driving_theory_questions_de.json > fragen_c1.json

# Keep only class-specific questions
python3 filter_questions.py B --specific-only > questions_b_part2.json
```

The filter follows the published class B files. It includes all 630 part 1
questions plus the part 2 questions tagged with the exact class. For example,
`A` does not match `A1`. Class names are case-insensitive. The output preserves
question order, answers and media paths. Use a new filename for each output.

Run `python3 -m unittest test_filter_questions` to check both languages.

## Where the questions come from

The files are scraped from clickclickdrive.de by `scraper.py` (English) and
`scraper_de.py` (German). The official catalogue of TÜV | DEKRA arge tp 21 is
licensed and not published as open data, so it is not checked directly.

clickclickdrive.de still serves questions that have left the official
catalogue. `retired_questions.json` lists each one with the date it was
removed and the pages that say so: fuehrerschein-bestehen.de marks it as no
longer in the catalogue and the current chapter on fahrschule.de leaves it
out. The scrapers and `refresh_intros.py` drop those ids from every export.
To retire another question, add it there with its sources and run
`uv run python refresh_intros.py`. It rewrites the exports from the current
JSON files and reads only each question's page for its intro, so it needs no
full rescrape.

`uv run python -m unittest test_catalogue` checks the scraper against saved
pages in `fixtures/` and the published files against the retired list.

Corrections are welcome as pull requests. Change the scraper or
`retired_questions.json` rather than the exported files, since a rescrape
overwrites them.
