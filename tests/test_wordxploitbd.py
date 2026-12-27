"""Tests for WordXploitBD's core generation primitives.

The full generators emit millions of candidates, so these tests exercise the
pure transforms and the `add` invariant ("every generated password is 8-20
characters, no duplicates") directly, which is what the output guarantees rest
on.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import wordxploitbd as w  # noqa: E402


def test_smart_leetify_replaces_first_occurrence_only():
    assert w.smart_leetify("aeios") == "@310$"
    # only the first 'a' is leetified
    assert w.smart_leetify("banana") == "b@nana"
    # a word with no leetable chars is unchanged
    assert w.smart_leetify("xyz") == "xyz"


def test_case_variations():
    assert w.case_variations("Shoaib") == {"Shoaib", "shoaib", "SHOAIB"}


def test_partial_leet_variants_includes_original_and_full_leet():
    variants = w.partial_leet_variants("shoaib")
    assert "shoaib" in variants
    # len >= 5 adds the fully leetified form
    assert w.smart_leetify("shoaib") in variants


def test_add_enforces_length_bounds():
    buffer, seen = [], set()
    w.add("short", buffer, seen, "/dev/null")          # 5 chars -> rejected
    w.add("x" * 21, buffer, seen, "/dev/null")         # 21 chars -> rejected
    w.add("goodpass", buffer, seen, "/dev/null")       # 8 chars -> kept
    w.add("x" * 20, buffer, seen, "/dev/null")         # 20 chars -> kept
    assert "goodpass" in buffer
    assert "x" * 20 in buffer
    assert "short" not in buffer
    assert "x" * 21 not in buffer
    assert all(8 <= len(p) <= 20 for p in buffer)


def test_add_dedupes():
    buffer, seen = [], set()
    w.add("repeated123", buffer, seen, "/dev/null")
    w.add("repeated123", buffer, seen, "/dev/null")
    assert buffer.count("repeated123") == 1


def test_force_write_basic_emails(tmp_path):
    out = tmp_path / "emails.txt"
    w.force_write_basic_emails(["Shoaib", "Oly"], str(out))
    lines = out.read_text().splitlines()
    assert "shoaib@gmail.com" in lines
    assert "oly@gmail.com" in lines


def test_add_common_passwords_only_in_bounds(tmp_path):
    out = tmp_path / "common.txt"
    w.add_common_passwords(str(out))
    if out.exists():
        for line in out.read_text().splitlines():
            assert 8 <= len(line) <= 20
