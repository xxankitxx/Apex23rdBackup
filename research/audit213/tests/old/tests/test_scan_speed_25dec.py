"""25 Dec, tester K6-9: Monday's start stood still 11 to 13 minutes without a word while the
preflight looked through about 1 GB of text files for credential-shaped strings.

The quick way must give exactly the answers of the plain pattern, on every text, and the start
must say what it is doing before it looks. Credential-shaped strings are assembled at run time,
so the scanner never finds a literal in this file.

py -3.13 -m pytest tests/test_scan_speed_25dec.py -q"""
import os
import random
import sys
import tempfile
import time

os.environ.setdefault("APEX_DATA", tempfile.mkdtemp(prefix="apex_test_"))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from apex import config  # noqa: E402
import run_apex  # noqa: E402

A, S = "api", "session"
WORDS = [A + "_key", A + "key", A + "_secret", A + "secret", S + "_token", S + "token"]
ODD = ["\u0130", "\u0131", "\u017f", "\u212a"]       # letters the case-blind pattern also takes for i, s and k


def plain(text):
    """The pattern as it always was: the reference every answer is held against."""
    return [m.group(2) for m in run_apex.KEYLIKE.finditer(text) if not run_apex.PLACEHOLDER.search(m.group(2))]


def made_up(rng):
    def word():
        w = rng.choice(WORDS)
        w = "".join(c.upper() if rng.random() < .3 else c for c in w)
        if rng.random() < .06:                                    # one letter replaced by its odd twin
            i = rng.randrange(len(w))
            w = w[:i] + rng.choice(ODD) + w[i + 1:]
        return w

    def value():
        n = rng.choice([3, 7, 8, 9, 12, 20])
        v = "".join(rng.choice("abcXYZ019/=._-") for _ in range(n))
        return rng.choice([v, v, v, "example" + v, "<" + v + ">", "xxx" + v, v + "...", word() + "=" + v])

    parts = []
    for _ in range(rng.randrange(1, 14)):
        kind = rng.random()
        if kind < .45:
            q1, q2, q3 = (rng.choice(["", "", '"', "'"]) for _ in range(3))
            parts.append(q1 + word() + q2 + rng.choice(["", " ", "\t"]) + rng.choice(":=") + rng.choice(["", " "]) + q3 + value())
        elif kind < .6:
            parts.append(word())
        elif kind < .7:
            parts.append(rng.choice(["rapid", "capital", "session notes", "apis", "API", "Session", A, S + "_", A + "_"]))
        else:
            parts.append(value())
    return rng.choice(["", " ", ",", "\n", '"', "'", ";", "="]).join(parts) if rng.random() < .5 else \
        "".join(p + rng.choice([" ", ",", "\n", '"', "'", "", "=", ":"]) for p in parts)


def test_quick_way_gives_the_answers_of_the_plain_pattern():
    rng = random.Random(25122026)
    texts = [made_up(rng) for _ in range(6000)]
    assert sum(1 for t in texts if plain(t)) > 1500 and sum(1 for t in texts if not plain(t)) > 500   # both kinds are in the sample
    wrong = [t for t in texts if run_apex.credential_hits(t) != plain(t)]
    assert not wrong, (len(wrong), wrong[:3])


def test_quick_way_on_the_hard_shapes():
    k, v = WORDS[0], "k3J9sL2mQ8vX"
    hard = [
        k + "=" + v, '"' + k + '": "' + v + '"', k.upper() + "=" + v + "\n", "'" + k + "' : '" + v + "'",
        k + "=xx" + k + "=" + v,                      # a second word inside the first value: one answer, not two
        k + "=example_" + k + "=" + v,                # the outer value is a stand-in and swallows the inner word
        k + "=" + v + " " + k + "=" + v,              # two apart: two answers
        k + "=" + v + k + "=" + v,                    # the second word starts inside the first value
        '"' + k + '"' + k + "=" + v,
        "x" + k + ":=" + v, k + " = short", k + "=", k, "",
        k.replace("i", ODD[1]) + "=" + v, k.replace("k", ODD[3]) + "=" + v, WORDS[4].replace("s", ODD[2], 1) + "=" + v,
        k.replace("i", ODD[0]) + "=" + v, ODD[0] + " " + k + "=" + v, "\u1e9e " + k + "=" + v,
        "\n".join(k + "=" + v + str(i) for i in range(50)),
        (k + "=" + v + ",") * 30,
    ]
    for t in hard:
        assert run_apex.credential_hits(t) == plain(t), t
    assert run_apex.credential_hits(k + "=xx" + k + "=" + v) == ["xx" + k + "=" + v]
    assert run_apex.credential_hits(k + "=example_" + k + "=" + v) == []


def test_quick_way_is_many_times_faster_on_ordinary_text():
    big = "lorem ipsum rapid capital, session notes 12345 and a table row;0.25;NIFTY;25450\n" * 30000   # 2.4 MB, no credential
    assert plain(big[:200000]) == []

    def best(fn, text):
        took = []
        for _ in range(3):
            t = time.perf_counter()
            fn(text)
            took.append(time.perf_counter() - t)
        return min(took)

    slow, quick = best(plain, big), best(run_apex.credential_hits, big)
    assert run_apex.credential_hits(big) == []
    assert quick * 8 < slow, f"quick {quick:.3f} s against plain {slow:.3f} s"


def test_the_start_says_what_it_does_before_it_looks(monkeypatch, capsys):
    said = []

    def looked(root):
        said.append(capsys.readouterr().out)
        return []

    monkeypatch.setattr(config, "SUMMIT_LIVE_PARALLEL", True)
    monkeypatch.setattr(run_apex, "summit_preflight", lambda day: None)
    monkeypatch.setattr(run_apex, "summit_preflight_shape", lambda day: None)
    monkeypatch.setattr(run_apex, "scan_credentials", looked)
    run_apex.cmd_preflight("", offline=True)
    assert len(said) == 1 and "text files" in said[0] and "minute" in said[0], said
