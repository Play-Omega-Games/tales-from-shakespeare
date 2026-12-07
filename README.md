# Tales from Shakespeare

Tale plan for the 🎭 Tales from Shakespeare Grok Bot template by Omega Games, part of the Omega Home Library (Story Shelf, ages 8 to 13). Once a week a family reads one of Shakespeare's stories aloud together, word for word from a public domain book:

- Tales from Shakespeare, Charles and Mary Lamb, 1807 (Project Gutenberg #1286, marked "Public domain in the USA."): 20 tales, 14 comedies and 6 tragedies, split into 40 read-aloud parts

Each tale comes with a who's-who card, a few voices for listeners to read aloud, talk-it-over questions, a big question when the tale ends and, for eleven tales, a line of Shakespeare's own words that appears in the Lambs' text. Text only: no illustrations from any edition are used.

## Quick start

```
python3 scripts/build.py --fetch
python3 tests/test_plan.py
python3 scripts/dry_run.py usual
python3 scripts/dry_run.py custom
python3 scripts/check_links.py
python3 scripts/check_standards.py
```

A bot loads `plans/tales-from-shakespeare.json` and `plans/standards.json` from `https://raw.githubusercontent.com/Play-Omega-Games/tales-from-shakespeare/main/plans/`. If that fails, it downloads `scripts/parse.py`, `scripts/parts.py`, `scripts/build.py` and the three files in `curation/` and rebuilds both from the public source.

## Plan format

`meta`, `orders`, `tales` and `parts`.

- `tales` (20): `id`, `no` (book order), `title`, `caps` (the book's heading), `kind` (comedy or tragedy), `words`, `minutes`, `who` (name and one line, by Omega Games), `voices` (characters for listeners to read), `line` (a phrase of Shakespeare's that appears word for word in the tale, and the part it is in, or null), `big` (the tale-end question for ages 8 to 10 and 11 to 13) and `parts`.
- `parts` (40): `id`, `tale_no`, `tale`, `part`, `parts`, `words`, `minutes` (words at 150 a minute), `text`, `tale_ends`, `content`, `source` and `standards`. Each tale is split once, at a paragraph break chosen at a scene change near the middle (`curation/splits.tsv`).
- `content`: `severity` (none, low, medium, high), `note` (for grown-ups, before medium and high parts) and, for high parts, `skip_summary`. No part is left out of the plan.
- `orders`: `best_known`, `comedies_first`, `tragedies_first` and `mixed` (a comedy, then a tragedy).
- `standards`: Common Core reading codes the talk-it-over and tale-end questions support practice toward. Text and the required copyright notice are in `plans/standards.json`. Not accredited, and not a replacement for any state requirement.
- `meta.next_shelf`: bots suggested for later, Sonnet a Day first. A `link` of null means that bot isn't published yet, and the bot leaves it off the card.

Story text is copied word for word, line breaks included. Only line endings are normalised and the Gutenberg header and licence are left out.

## Files

- `plans/`: the plan and `standards.json`.
- `curation/tales.json`: who's who, voices, Shakespeare lines and tale-end questions. `curation/content.tsv`: the content review. `curation/splits.tsv`: where each tale's second part begins.
- `scripts/parse.py` splits the book into tales and paragraphs. `scripts/parts.py` makes the two parts. `scripts/scan.py` lists words worth a second look, for the content review. `scripts/build.py --fetch` downloads the source into `./src` and rebuilds `plans/` (standard library only).
- `scripts/check_links.py` checks every link in the plan, skills and README. `scripts/check_standards.py` downloads the official standards PDF and checks every code's text word for word (needs `pdftotext`).
- `scripts/dry_run.py` follows the weekly skill's rules on sample settings: three story weeks, pause and resume, Start over and a second pass, skipping and putting off.
- `tests/test_plan.py`: offline checks: both parts of every tale together equal the book's text with nothing dropped, part sizes, notes, summaries, Shakespeare lines, orders and standards.
- `MANIFEST.txt`: every file with its size and SHA-256.

## License

The plan and the curation text are CC0 1.0. Code is MIT. The quoted standards text keeps its own license and notice. See `LICENSE`.

Questions or ideas? Contact Omega Games at john@playomega.games.
