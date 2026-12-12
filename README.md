# driving-theory

All of TÜV and DEKRA German driving theory exam questions and answers in English

## Question Banks

- [English Questions](./driving_theory_questions.md) - Complete set of driving theory questions in English
- [German Questions](./driving_theory_questions_de.md) - Complete set of driving theory questions in German (Deutsch)
- [English Questions, class B only](./driving_theory_questions_b.md) - The 1592 questions in the car (class B) pool
- [German Questions, class B only](./driving_theory_questions_de_b.md) - Same pool in German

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

The filter follows the published class B files. It includes all 823 part 1
questions plus the part 2 questions tagged with the exact class. For example,
`A` does not match `A1`. Class names are case-insensitive. The output preserves
question order, answers and media paths. Use a new filename for each output.

Run `python3 -m unittest test_filter_questions` to check both languages.
