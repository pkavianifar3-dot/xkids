# Working in xkids

- This repository is the staging target for the static public artifact from `pkavianifar3-dot/private-equity`. Keep production source, secrets, and internal data out of this public repository.
- `site/` is the deployed tree. Import an approved release as a complete replacement without rebuilding or editing any extracted files. Keep tooling and `release-receipt.json` outside `site/`.
- Use Node 24 and Python 3. Run `npm ci`, `npx playwright install chromium`, and `npm test`. On Windows use the `.cmd` launchers if PowerShell blocks `.ps1`.
- Use a PR for changes to `main`. Keep the `staging-smoke` job name stable; branch protection uses it.
- See README.md for the ZIP receipt, staging checks, and separate authorization for production deployment.
