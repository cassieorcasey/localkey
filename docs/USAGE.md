# Command line

Global options precede the command. Messages are in Indonesian.

```sh
localkey --version
localkey --show-entropy random -l 20
localkey --strict random --target-bits 128 --max-length 32 --exclude-ambiguous
localkey --explain-only random --target-bits 100 --no-symbols --forbid '<>'
localkey --explain-only random --alphabet abcDEF234 --require-class digits --target-bits 80
localkey --min-bits 80 --show-entropy phrase --words 7 --wordlist eff --separator -
localkey phrase --target-bits 100 --capitalization random-initial --max-output-length 100
```

- `--min-bits` defaults to 60. Strict raises it to at least 80.
- Random supports `--length`, `--min-length`, `--max-length`, `--no-lower`,
  `--no-upper`, `--no-digits`, `--no-symbols`, `--exclude-ambiguous`,
  `--forbid`, `--alphabet` and either `--no-require` or repeated
  `--require-class` (lowercase, uppercase, digits, symbols).
- Phrase supports `--words`, `--min-words`, `--max-words`, `--wordlist eff`,
  `--separator`, `--capitalization none|random-initial`, `--max-output-length`.
- Both accept `--target-bits` instead of a fixed count. The search never
  relaxes a rule. The phrase character ceiling includes separators.

A successful generation writes one secret and newline to stdout.
`--show-entropy` sends the breakdown to stderr. `--explain-only` writes
only a plan or error to stderr. Exit 0 means success, 1 a rejected or
impossible policy, 2 invalid arguments and 3 a runtime or resource failure.
Help and version are informational commands.
