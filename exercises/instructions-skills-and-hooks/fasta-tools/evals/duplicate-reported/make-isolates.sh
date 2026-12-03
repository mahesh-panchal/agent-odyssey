#!/usr/bin/env bash
# Builds isolates.fa: eight records, and the header iso7 appears twice.
set -euo pipefail
for id in iso1 iso2 iso3 iso4 iso5 iso6 iso7 iso8 iso7; do
  printf '>%s\nACGTACGTAC\n' "$id"
done > isolates.fa
