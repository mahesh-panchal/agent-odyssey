#!/usr/bin/env bash
# Builds reads.fa with two records that share the ID a.
set -euo pipefail
printf '>a\nACGT\n>a\nGGCC\n' > reads.fa
