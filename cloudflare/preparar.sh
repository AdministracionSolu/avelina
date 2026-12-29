#!/usr/bin/env bash
# Arma .cf/ con los archivos del sitio, listo para `wrangler deploy`.
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf .cf && mkdir .cf
git ls-files | grep -v -E '^(README.md|CNAME|\.nojekyll|\.gitignore|fuente/.*|\.github/.*|cloudflare/.*)$' | rsync -a --files-from=- . .cf/
# Las direcciones de prueba (workers.dev) no se indexan.
printf '\nhttps://:sitio.:cuenta.workers.dev/*\n  X-Robots-Tag: noindex\n' >> .cf/_headers
