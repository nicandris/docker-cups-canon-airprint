# Changelog

Fork releases of `ghcr.io/nicandris/docker-cups-canon-airprint`. The top `## X.Y.Z` section
is the version: a PR that adds one releases it on merge (git tag, GitHub release with that
section as notes, image `:X.Y.Z`). A merge without a new section only refreshes `:latest`,
as does the weekly rebuild for Debian security fixes.

Versions up to 0.3.5 are upstream's, see
[tigattack/docker-cups-canon-airprint](https://github.com/tigattack/docker-cups-canon-airprint/tags).

## 0.4.2

- The printer idle check only runs when `PRINTER_IDLE_WEBHOOK_URL` is set. Without it, a Python
  process started every minute just to find it had nowhere to report to.

## 0.4.1

- A `CUPS_ADMIN_PASSWORD` containing a space no longer crashes the start; a non-ASCII one now
  says why it aborts. An admin user name that merely matched part of `/etc/shadow` is created.
- The admin password is no longer written to the container log (except with `CUPS_ENV_DEBUG=yes`).
- `docker stop` shuts cupsd down cleanly instead of killing it after 10s.
- A failed `cupsctl` or `lpadmin` step no longer runs the opposite setting or skips the rest.
- AirPrint services are published at start, and a raw queue no longer breaks generating them.
- Power scripts: a failed idle webhook is retried; a powered-off printer no longer crashes the
  power-on hook; the power-on webhook keeps its query string.

## 0.4.0

First fork release, on top of upstream 0.3.5.

- Base pinned to `debian:bookworm-slim`, with `apt upgrade` at build time.
- Canon cnijfilter2 6.80 → 6.90 (adds PPDs for 20 newer models; filters and the TS3300 PPD
  are unchanged). The download is now checked against a sha256, so a changed tarball fails
  the build.
- Published to GHCR for `linux/amd64` and `linux/arm64`, built on native runners.
- CI rebuilds weekly and on every push to `master`; scheduled and manual runs skip the layer
  cache so the security upgrade actually lands.
