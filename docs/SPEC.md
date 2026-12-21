# LocalKey 1.0.0 API

`plan(request)` validates the policy and returns a frozen GenerationPlan
with mode, effective_length (characters or words), pool_size, target_bits,
minimum_bits, accepted, strength and entropy. A fixed request below the
minimum returns a rejected preview. An impossible target raises
UnsatisfiablePolicy with maximum_bits when a length is feasible.

`generate(request)` plans before drawing. The frozen GenerationResult exposes
value and plan. The value is excluded from repr. Never serialize this object.
Errors in localkey.errors are InvalidPolicy, UnsatisfiablePolicy,
BelowMinimumEntropy, ResourceError and GenerationExhausted.

Both requests accept positive finite minimum_bits (default 60), strict
(default False, raises minimum to at least 80) and optional target_bits at
least equal to the effective minimum. Choose either a target or a count.

| RandomRequest | Contract |
| --- | --- |
| length, min_length, max_length | 1–256, fixed default 20 |
| enabled_classes | Tuple of lowercase, uppercase, digits, symbols. Default all |
| required_classes | Tuple subset of available classes. Default all enabled for standard, empty for custom. An empty tuple disables coverage |
| alphabet | 2–94 distinct printable ASCII characters excluding space. Incompatible with enabled_classes |
| exclude_ambiguous, forbidden_characters | Remove 0Oo1lI and vertical bar if enabled, then user exclusions |

| PhraseRequest | Contract |
| --- | --- |
| words, min_words, max_words | 1–32, default adaptive target max(80, minimum) |
| wordlist_id | eff |
| separator | One printable ASCII non-letter, default hyphen |
| capitalization | none or random-initial |
| output_max_chars | Optional positive integer, checked against the longest possible output |

EntropyReport contains model, integer possibilities, baseline_bits,
constraint_penalty_bits, randomization_bits, final_bits and
acceptance_probability. Strength is weak below 60, fair below 80 and
strong otherwise. These project labels do not change with strict mode.

The old random_password primitive retains its own Result and permits low
entropy. Use generate to enforce a threshold.
