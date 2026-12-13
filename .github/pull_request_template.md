## What this changes

## Checks

- [ ] `python -m ruff check hammerlane tests scripts examples`
- [ ] `python -m pytest -q`
- [ ] Features use only what was known on the snapshot date
- [ ] Any new result states the snapshot, split, training rows, repeats and device
- [ ] No new files in `data/raw/`, and no real carrier names or contacts
