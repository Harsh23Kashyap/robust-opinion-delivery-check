# Site: Step 2 delivery check for Robust Opinion Maximization

A static page with one application, the case inspector, and one measured chart, the gap ruler.

- Build: `npm ci && npm run build`. `build/project_data.py` writes `public/data.json` from the validated seed files only, and stops if a validation did not pass or an input hash changed. Vite then writes `dist/` with `index.html`, `404.html` and `data.json`.
- Check the projection: `npm run check` compares every field of `dist/data.json` with `claims.json` and `results/`.
- Check a downloaded case record: from the study folder, `python3 website/tools/check_export.py <record.json>`.
- Base path: set `SITE_BASE` at build time (default `./`).
- Design notes are in `UI-SPEC.md`, and the visual review is in `UNSLOP_REVIEW.md`.
