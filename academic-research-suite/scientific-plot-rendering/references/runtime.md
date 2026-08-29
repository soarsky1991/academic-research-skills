# Golden rendering runtime

The golden publication path needs an isolated Python environment containing `matplotlib`, `pandas`, `seaborn`, `Pillow`, and `fontTools`. Do not install these into system Python or bundle the environment in this Skill.

Invoke `scripts/render_palmer_publication_figures.py` only with that isolated interpreter. The script verifies the committed full-data and profile hashes before drawing; no dependency fallback can be reported as a golden PASS. The standard-library `render_palmer_scatter.py` is retained solely as a `BLOCKED_DEPENDENCY` preview path.
