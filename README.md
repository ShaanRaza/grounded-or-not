# Policy claim checker

Use Python 3.9+ from this directory. No packages, network or API key required.
With policy and answer text in shell variables, run

    python3 check.py -- "$REFERENCE" "$ANSWER"

You can also pass two quoted strings directly or import check(reference, answer)
from check.py. The JSON array follows answer order. Each claim has a verdict
and either the matching evidence or a reason. Invalid input exits with status 2.

## Matching rules

Use one complete sentence per claim. Both inputs split only at a period,
question mark or exclamation mark followed by whitespace. The end of the input
also ends a statement. Semicolons and line breaks alone stay inside statements
to keep conditions attached. Use plain prose for the reference. In each
blank-line-separated paragraph, the checker ignores everything from the first
line beginning with a list marker through the end of that paragraph. Items may
inherit a condition from a heading. Repeat that condition within each complete
sentence if you want those statements checked as evidence.

Recognized markers are -, * or • and digits followed by a period or closing
parenthesis, with optional indentation and a required space or tab after the
marker. In answers, markers are removed before splitting. Put each item on
its own line and end each sentence with punctuation. Inline numbering is
not handled. Fragments without letters or digits are ignored. Reference
statements ending in a question mark, including one followed by straight or
curly closing quotes, are excluded. The first matching passage supplies evidence.

Matching is case-sensitive and requires a whole statement. Keys use Unicode
NFC, collapse whitespace and ignore one final period. JSON escapes non-ASCII
characters so even ASCII terminals can display it. JSON decoding restores the
original characters. The example runner reads UTF-8 and decodes CLI output as UTF-8.

Unsupported means no match was found. Paraphrases, capitalization differences
and equivalent quantities can be missed. Compound sentences and unpunctuated
lists may receive one verdict. The splitter ignores periods ending e.g.,
i.e., Mr., Ms., Mrs., Dr. and Prof. regardless of case. If one ends a real
sentence, the next sentence may be merged with it and valid support missed.
Other abbreviations may still cause false boundaries.
Separate sentences may limit or contradict a matching passage. Review those
relationships manually.

## Verification

Run implementation tests with

    python3 -m unittest -v

Run all three included cases from examples.json with

    python3 run_examples.py

The runner calls the CLI for each case and checks the verdicts in claim order.
It exits nonzero for incomplete cases or unexpected verdicts.
