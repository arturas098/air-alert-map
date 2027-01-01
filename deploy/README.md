# Oracle VPS deployment (ARM64 or AMD64)

This deployment does not change GitHub Pages or the Actions workflow. Keep them running until the new instance is tested.

## Requirements

- Ubuntu with Docker Engine and the Compose v2 plugin, Git and adequate free-tier resources.
- A read-only GitHub deploy key for this repository if it becomes private.
- A reverse proxy with HTTPS for public access. The Compose web port is bound only to localhost intentionally. Do not expose SSH or the collector to the public internet unnecessarily.

## Setup

From a checkout of this branch:

    umask 077
    touch .env
    chmod 600 .env
    docker compose config --quiet
    docker compose build
    docker compose up -d
    docker compose ps
    docker compose logs --tail=50 collector

Optional: put your existing UKRAINEALARM_KEY and ALERTS_IN_UA_TOKEN in .env on the server only. Never commit them. No GitHub token is required by the collector. Set WEB_PORT in .env if 8080 is occupied.

The collector writes alerts.json and the 48-hour history to a persistent volume; the website exposes only the two JSON files and built HTML pages. Its private cache is not exposed. The collector refreshes every 90 seconds (or longer if source requests take longer), and the browser continues to check every 20 seconds. Existing alert sources, offline/stale warnings and TV view are preserved. No new alert sources are added.

## Verify before cutover

    curl -fsS http://127.0.0.1:8080/ >/dev/null
    curl -fsS http://127.0.0.1:8080/tv.html >/dev/null
    curl -fsS http://127.0.0.1:8080/alerts.json | python3 -m json.tool >/dev/null
    curl -fsS http://127.0.0.1:8080/history.json | python3 -m json.tool >/dev/null
    curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8080/ua-cache.json

The last command should return 404. Verify live timestamps and source statuses, offline/stale behavior, and mobile/TV UI. If desired, copy trusted previous history from the data branch into the persistent volume **before** starting the collector (use the same history.json schema and ownership 10001); otherwise history will begin from the new deployment. Keep backups off the VPS.

Configure the HTTPS reverse proxy (for example Caddy or a Cloudflare Tunnel using your own domain) and verify from a phone off the local network. Only after verification: disable the previous collect-alerts Actions workflow; update public links; make the GitHub repository private if desired. The old github.io address may stop working under GitHub Free after the visibility switch. Public browser HTML/JS is inherently visible, even with a private repository; collectors, credentials and Git history aren't served.

## Updating

On the VPS use a read-only deploy key and fetch the approved deployment branch. After reviewing changes:

    git pull --ff-only
    docker compose up -d --build

Use a systemd timer or a restricted deployment service for automated updates once SSH access and the target branch are agreed. Keep the prior commit for rollback. Never use docker compose down -v unless intentionally deleting all persisted data.

This is not an official emergency warning service. Continue to follow official warnings and sirens.
