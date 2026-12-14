# Requirement: slugify

Add `slugify(title)` to `slug.py`.

1. The result is lower-case.
2. Each run of characters that are not letters or digits becomes one hyphen.
3. The result has no hyphen at the start or the end.
4. An empty title, or one with no letters or digits, raises `ValueError`.
5. `USAGE.md` shows one call of `slugify` and its result.
