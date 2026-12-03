# Dry run versus a wrong command

Checked 2026-12-03 with Snakemake 9.27.2 via `pixi exec -c conda-forge -c bioconda snakemake`. A rule with `shell: "wc -l data/a.txt > {output}"` over samples a (2 lines) and b (5 lines): `snakemake -n` plans `count_lines` x2 and `all` x1 and reports no problem. `snakemake -c1` completes and both outputs read `2 data/a.txt`. Used in `pipelines/dry-run-first.qmd`.
