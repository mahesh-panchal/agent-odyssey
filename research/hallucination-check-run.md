# Checks behind the Spot Hallucinations exercise

Checked 2026-12-03. Run on the maintainer's machine.

- `grep -c ">" tiny.fasta` prints 3.
- `python3 gc.py tiny.fasta --min-length 11` prints all three sequences (50.0, 20.0, 25.0) with no error, although only seq1 (12 bases) is that long. Re-run 2026-12-05. The script reads only `sys.argv[1]`.
- `https://doi.org/api/handles/10.1000/ao.fake.2026` returns HTTP 404. `https://doi.org/api/handles/10.1038/171737a0` returns 200. The real DOI is the 1953 Watson and Crick paper in Nature (171, 737).
- The invented DOI uses prefix 10.1000, which belongs to the DOI Foundation itself, and a suffix made up for the course.

Used in `zones/checking-output/spot-hallucinations.qmd`.
