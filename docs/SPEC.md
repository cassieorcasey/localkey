# LocalKey 1.1.0 API

`plan(request)` validates the policy and returns a frozen GenerationPlan
with mode, effective_length (characters or words), pool_size, target_bits,
minimum_bits, accepted, strength and entropy. Additive diagnostics include
sampling_strategy (exact-unrank or independent-words), minimum_margin_bits
and target_margin_bits (None without target). A fixed request below the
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
| class_limits | Keyword-only tuple of ClassLimit(name, min_count=0, max_count=None); inclusive counts 0–256; exact when min=max |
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

Class limits are canonical, unique, and intersect with required classes (effective
minimum is max(explicit minimum, required minimum)). Empty classes have zero
capacity; positive minima on them or a required maximum of zero are unsatisfiable.
Invalid types, duplicate names, booleans, or min>max are invalid policies.
Maxima of zero on optional classes do not shrink the baseline alphabet.

Modern random counts and samples exactly via integer rank. The counter limits each
operation to 50,000 memo states and 200,000 child transitions, cumulative across
candidate lengths. ResourceError with reason_code constraint_budget_exceeded
means computation did not finish; it does not imply an impossible policy or
report a partial maximum. Target scanning returns the first feasible length,
or the actual maximum measured over all feasible lengths if the target fails.

The old random_password primitive retains its own Result and permits low
entropy. Use generate to enforce a threshold.
