import itertools
import math
from collections import Counter as Frequencies

import pytest

from localkey import ClassLimit, RandomRequest, generate, plan
from localkey.constraints import Counter
from localkey.entropy import valid_count
from localkey.errors import ResourceError
from localkey.policy import CLASSES, normalize_random


@pytest.mark.parametrize("alphabet", ["ab", "aB", "aB1", "abC1?", "abCD1?"])
def test_rank_bijection(alphabet: str) -> None:
    policies: list[tuple[ClassLimit, ...]] = [
        (),
        (ClassLimit("lowercase", 1, 2),),
        (ClassLimit("digits", 0, 1), ClassLimit("uppercase", 0, 1)),
        (ClassLimit("lowercase", 0, 0),),
    ]
    for limits in policies:
        policy = normalize_random(
            RandomRequest(alphabet=alphabet, class_limits=limits)
        )
        counter = Counter(policy)
        for length in range(1, 6):
            expected = set()
            for chars in itertools.product(alphabet, repeat=length):
                if all(
                    limit.min_count <= sum(c in CLASSES[limit.name] for c in chars)
                    <= (limit.max_count if limit.max_count is not None else length)
                    for limit in limits
                ):
                    expected.add("".join(chars))
            root = counter.root(length)
            size = counter.count(root)
            assert size == len(expected)
            outputs = {counter.unrank(root, rank) for rank in range(size)}
            assert outputs == expected
            if size:
                with pytest.raises(ValueError):
                    counter.unrank(root, size)
                with pytest.raises(ValueError):
                    counter.unrank(root, -1)


@pytest.mark.parametrize("length", [4, 5, 20, 64, 128, 256])
def test_required_oracle(length: int) -> None:
    policy = normalize_random(RandomRequest())
    counter = Counter(policy)
    assert counter.count(counter.root(length)) == valid_count(policy.sizes, length)


def test_required_oracle_all_lengths() -> None:
    policy = normalize_random(RandomRequest())
    counter = Counter(policy)
    for length in range(1, 257):
        assert counter.count(counter.root(length)) == valid_count(policy.sizes, length)


def test_vectors() -> None:
    p = plan(
        RandomRequest(
            length=3,
            alphabet="aB1",
            minimum_bits=1,
            class_limits=(ClassLimit("digits", 1, 1), ClassLimit("lowercase", 1)),
        )
    )
    assert p.entropy.possibilities == 9
    assert p.entropy.final_bits == math.log2(9)
    assert p.entropy.acceptance_probability == 9 / 27


@pytest.mark.parametrize("cap", [{"state_cap": 1}, {"transition_cap": 1}])
def test_budget(cap: dict[str, int]) -> None:
    counter = Counter(normalize_random(RandomRequest()), **cap)
    with pytest.raises(ResourceError) as error:
        counter.count(counter.root(20))
    assert error.value.reason_code == "constraint_budget_exceeded"


@pytest.mark.statistical
def test_exact_string_uniformity() -> None:
    request = RandomRequest(
        alphabet="aB1",
        length=3,
        minimum_bits=1,
        class_limits=(ClassLimit("digits", 1, 1), ClassLimit("lowercase", 1)),
    )
    counts = Frequencies(generate(request).value for _ in range(9_000))
    assert len(counts) == 9
    # Nine equiprobable bins give eight degrees of freedom. The exact
    # chi-square survival function for even df=8 is this finite gamma sum.
    statistic = sum((n - 1000) ** 2 / 1000 for n in counts.values())
    x = statistic / 2
    p = math.exp(-x) * sum(x**k / math.factorial(k) for k in range(4))
    assert p > 0.001
