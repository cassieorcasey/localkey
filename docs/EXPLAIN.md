# Counting the possible outputs

For length L and a filtered alphabet of size n, start with n^L strings.
For every subset S of required, disjoint classes add
(-1)^|S| × (n − sum of sizes in S)^L. The empty subset supplies the
initial n^L term exactly once. Optional characters stay in n.

The resulting integer N counts valid outputs. Each attempt has probability
N/n^L of acceptance. Independent uniform attempts give each accepted string
the same probability, including under the 10,000-attempt cutoff conditional
on success. The generator returns an error at exhaustion. Per-character
frequencies can differ after conditioning on mandatory classes.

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
