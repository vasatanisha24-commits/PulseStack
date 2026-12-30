# Deployment and portfolio acceptance checklist

This is a checklist, not a claim that deployment or testing already happened. Record results only after observing them.

## Before public deployment

- [ ] Local backend tests and frontend build/lint pass.
- [ ] GitHub Actions manual hosted demo build succeeds if run.
- [ ] Render Blueprint selects exactly one Free web service with no paid disk or other paid resources.
- [ ] No secrets, database files, genuine personal records or credentials are committed.
- [ ] Public site clearly identifies the ephemeral demonstration.

## After deployment

- [ ] Open the actual assigned HTTPS URL and wait for cold startup.
- [ ] Run `python -B scripts/smoke_check.py <actual-origin> --wait 120`.
- [ ] Create a dedicated fictitious demonstration account with a unique password.
- [ ] Register an approved public endpoint and run a manual check.
- [ ] Review status, latency and observed history.
- [ ] Publish a deliberately public status page, then run the public-status check.
- [ ] Unpublish or rotate the link and confirm the old link is unavailable.
- [ ] Record the actual URL and test date in the README only after successful verification.
- [ ] Recheck the service after a restart; expect free demo records to be reset.

## Capture portfolio screenshots

Use a representative desktop viewport and a mobile viewport. Capture your own running application after loading fictional data. Do not expose real names, emails, passwords, tokens, private URLs or personal records. Do not represent a mockup as a working screenshot.

- Overview with measured data and 3D infrastructure scene.
- Endpoint table and incident/alert view.
- Reliability/history and infrastructure explorer.
- The deliberately public service status view.

Save sanitized PNG screenshots under a `docs/screenshots/` directory, then link the actual files from the README. Include only screenshots that exist.

## Presentation talking points

- Explain the scheduler/manual-check distinction, persisted measurements, alert evaluation and public-versus-private status data.
- State that the free hosted demo sleeps and does not promise continuous monitoring.
