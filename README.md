# Diamond Value Lab

Diamond Value Lab is an original baseball performance explorer that turns a hitter or pitcher stat line into an illustrative annual value range. It uses a transparent scoring model and shows the factors behind every estimate.

## What it includes

- Separate hitter and pitcher profiles
- Responsive, original browser interface
- Transparent performance scoring in `src/valuation.py`
- Salary midpoint and uncertainty range
- Factor-by-factor explanation
- FastAPI backend with plain HTML, CSS, and JavaScript
- Automated API and model tests
- Vercel-ready configuration

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn index:app --reload
```

Then open http://127.0.0.1:8000.

## Independent implementation

This project was inspired by the broad idea of approachable baseball valuation demonstrated by [eric8395/baseball-analytics](https://github.com/eric8395/baseball-analytics), but it was designed and written independently. It does not reuse that repository's source code, datasets, model files, notebooks, text, or visual assets. The estimator here is an original, documented educational model rather than a reproduction of the reference model.

The output is illustrative only. Real player contracts depend on many factors that a compact stat-line model cannot capture.
