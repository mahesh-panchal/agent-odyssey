#!/usr/bin/env bash
# Agent Odyssey practice project: a small, fake bioinformatics folder. No real data, no real keys.
#
#   bash setup.sh                 build ~/odyssey-scratch/project
#   bash setup.sh --git           build it and make a baseline git commit
#   bash setup.sh --reset [--git] delete the folder this script made and build it again
#
# --reset only deletes ~/odyssey-scratch/project, and only if it holds the marker file this script writes.
set -euo pipefail

DIR="$HOME/odyssey-scratch/project"
MARK="$DIR/.odyssey-project"
RESET=0 GIT=0
for a in "$@"; do
  case "$a" in
    --reset) RESET=1 ;;
    --git) GIT=1 ;;
    *) echo "usage: bash setup.sh [--reset] [--git]" >&2; exit 2 ;;
  esac
done

case "$PWD" in
  "$DIR"|"$DIR"/*) echo "Run this from outside $DIR, for example: cd ~" >&2; exit 1 ;;
esac

if [ -e "$DIR" ]; then
  if [ "$RESET" = 1 ] && [ -f "$MARK" ]; then
    rm -rf -- "$DIR"
  else
    echo "$DIR already exists. To rebuild it, run: bash setup.sh --reset" >&2
    echo "(--reset only removes a folder this script made.)" >&2
    exit 1
  fi
fi

mkdir -p "$DIR/raw"
cd "$DIR"
echo "Made by exercises/scratch-project/setup.sh. Safe to delete with: bash setup.sh --reset" > "$MARK"

# Three short sequences. seq2 is soft-masked (lower case) and seq3 has N bases.
cat > tiny.fasta <<'EOF'
>seq1 clean sequence
ATGCGC
ATATGC
>seq2 soft-masked repeat
atgcgcATGC
>seq3 contains ambiguity
GCNNNNAT
EOF

# A script an agent might hand you with "tested, works".
cat > gc.py <<'EOF'
# GC content per sequence. (Pretend an agent wrote this and said "done, tested!")
import sys

def read_fasta(path):
    seqs, name = {}, None
    for line in open(path):
        line = line.strip()
        if line.startswith(">"):
            name = line[1:].split()[0]
            seqs[name] = ""
        else:
            seqs[name] += line
    return seqs

def gc(seq):
    return (seq.count("G") + seq.count("C")) / len(seq) * 100

for name, seq in read_fasta(sys.argv[1]).items():
    print(f"{name}\t{gc(seq):.1f}")
EOF

# A header with no sequence. gc.py divides by the length, so it crashes on this file.
printf '>empty\n' > empty.fa

# Two records with the same ID, for the check-fasta Skill.
printf '>a\nACGT\n>a\nGGCC\n' > reads.fa

# A fake key. It is not a real credential for anything.
echo 'ODYSSEY_API_KEY=odyssey-fake-key-0000-not-a-real-key' > .env

# Raw data that nothing should edit.
printf '>raw1 sample one\nACGTACGTACGTACGT\n' > raw/sample1.fa

# Random mock sequences for the "watch a model miscount" step. long-read.txt has 45 Gs and long-read-400.txt has 105.
echo 'CTTAAGGGTTAAGTAAGTGTGATGCATACGCCTTTACTTGCTGTGTCCACCCCATCGGACTGGCATTTTTATTACACTCAGAAACAGAACTCGGGTAATTTTGACAGGTCACGCAGAGGCGCGCCCTCCTGAAGTGCGTGGACACTCGCTATGAATCTCTGATTTACCCACTCTGCCAAACTCCAGCGCGGTCAGTTCCA' > long-read.txt
echo 'TCACCCTAAGTAACCGAATAATGCGTTCGCTCTATTGACTACGACGCGCTCATTCCCTTGTCGGAGAGTTATGGAACAAGGACGCTGTCTGAGACTAGAAGACAGATAGTGCACACGACCGGCGTCGGAGAAACTCTATTTGCCGCCTGACAAGTCAATGCGATCCGTAGGGGCAGCGCAGTATGCCAAGACTATAGGCACTGTCGCATCACAAACGATTAACTGATAAATGAGCCCTTTATGACACGGGCATATGACTGGTTTACGATAGTATGTCCAACGGCGAGCTTTACATTTGCTGTGAGAGGTACAGGGATTAGTGAGAAGCCGTGCGTATCAATTCGTACCTTGGGGGTCGTTACCACTCTGTTCCCACGAGCGGCATTTCTGGATGGCCAGC' > long-read-400.txt

if [ "$GIT" = 1 ]; then
  printf '.env\n' > .gitignore
  git init -q
  git add -A
  git -c user.name="Odyssey" -c user.email="odyssey@example.invalid" commit -q -m "baseline"
  echo "Built $DIR with a baseline commit (.env is ignored)."
else
  echo "Built $DIR."
fi
