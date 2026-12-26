# Handoff

_2026-12-26. Overwrite when the state changes._

**Works:** `list`, and `plot` up to embedding, on MovieSum and local files. Page checked with synthetic vectors only.
**Blocked:** EmbeddingGemma access. Walter must accept the licence and run `.venv/bin/hf auth login`.
**Missing:** `story_trajectory.py` (D-006).

## Next
1. After login, run `.venv/bin/python trajectory.py plot "Pulp Fiction"`.
2. Run it again. Confirm that the vector cache is used.
3. Open the page. Read hover text along the path. Write the verdict for H1 in `research-log.md`.
4. Show Walter. Stop. Do not build compare mode before Walter agrees.
