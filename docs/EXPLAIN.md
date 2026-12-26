# Counting the possible outputs

For length L and a filtered alphabet of size n, start with n^L strings.
For every subset S of required, disjoint classes add
(-1)^|S| × (n − sum of sizes in S)^L. The empty subset supplies the
initial n^L term exactly once. Optional characters stay in n.

The inclusion-exclusion formula remains an independent oracle for required-only
rules and the legacy generator. For general class quotas, let a_i be class size
and c_i its count. Sum L! / product(c_i!) × product(a_i^c_i) over every feasible
count vector with sum(c_i)=L and inclusive min/max bounds.

The modern counter instead memoizes suffix states (remaining length, remaining
minima, remaining maxima). Its recurrence is C(state) = sum_i a_i × C(child_i),
with infeasible states zero and a valid empty suffix one. Maxima are clamped to
remaining length. The integer total N partitions all valid strings into disjoint
first-character blocks. A uniform rank in [0,N) is mapped to a string by subtracting
blocks and dividing by the suffix count; this is a bijection, giving each valid
string probability 1/N. No candidate password rejection is needed. Rank selection
may internally reject random integers to avoid bias. Acceptance_probability=N/n^L
is hypothetical acceptance under unconstrained sampling, not actual success rate.
Per-character frequencies can differ under class rules.

Legacy random_password still uses bounded rejection sampling, uniform conditional
on success. Computational budget exhaustion stops modern generation without output.

The report gives log2(N) bits. Penalty is log2(n^L) − log2(N). The planner
checks each feasible length in order using unrounded values. For the default
alphabet the first length meeting 128 bits is 20.

## Passphrases

With W unique lowercase words sampled independently with replacement, k
words give W^k choices. A known non-letter delimiter separates words
unambiguously and adds zero bits. Independent initial capitalization doubles
the choices at each position. For the longest word M a limit C requires
k × M + k − 1 ≤ C. No word is shortened or preferentially resampled.

## Rebuilding the EFF derivative

Obtain the [2016 EFF table](https://www.eff.org/files/2016/07/18/eff_large_wordlist.txt)
and run `python scripts/build_wordlist.py PATH_TO_TABLE`. The pinned input
is the text table with LF line endings including the final newline.
The script verifies dice order, removes the codes, maps drop-down, felt-tip,
t-shirt and yo-yo to dropdown, felttip, tshirt and yoyotoy, then checks
ASCII and uniqueness. The original also contains yoyo. Removing all hyphens
without a special case would collide. The resulting 7,776 words have maximum
length 9. See [hashes](../src/localkey/data/wordlists/metadata.json) and
[attribution](../src/localkey/data/wordlists/LICENSES/EFF.txt). Verify the
download in CI before release. No runtime download or substitute list exists.
