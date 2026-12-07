# website

Static site built with Vite. From this folder: `npm ci`, `npm run build` (projects data.json from results/ and writes dist/), `npm run check` (rebuilds the projection and compares every field), `npm run preview`.

SITE_BASE sets the base path (default ./). tools/check_export.py checks a JSON export from the seed inspector against data.json, claims.json and results/: `python3 website/tools/check_export.py <export.json>` from the package folder.
