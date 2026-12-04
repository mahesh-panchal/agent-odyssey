#!/usr/bin/env python3
"""Clean-machine check. Docker image with only python3, git and curl; every command a lesson's bash blocks
use must exist there, unless the course installs it earlier (see INSTALLED). Also runs setup.sh in the image.
Usage: python tools/clean_machine.py [--keep-going]   (needs Docker running)"""
import re, subprocess, sys, yaml
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMAGE = "agent-odyssey-clean"
DOCKERFILE = """FROM ubuntu:24.04
RUN apt-get update -qq && apt-get install -y -qq python3 git curl ca-certificates less >/dev/null
RUN useradd -m learner
USER learner
WORKDIR /home/learner
"""
# Commands the course installs, and the trunk quest from which they exist.
INSTALLED = {"ollama": "worries-name-the-fears", "claude": "agents-and-models-set-up-your-agent",
             "opencode": "agents-and-models-set-up-your-agent"}
# Optional or off-machine by design: named on the page with its own precondition.
BY_DESIGN = {"docker", "sudo", "apt", "apt-get", "brew", "bwrap", "socat", "sbatch", "squeue", "scancel", "srun",
             "bwa", "rsync", "ssh", "nextflow", "pip", "snakemake", "source", "sbatch", "module", "pixi", "ls-remote"}
SHELL_WORDS = {"if", "then", "else", "fi", "for", "do", "done", "while", "case", "esac", "in", "export", "unset",
               "set", "cd", "exit", "return", "true", "false", "read", "local", "echo", "printf", "test", "["}
PLACEHOLDER = re.compile(r"[<>]|\.\.\.|\$\(|^\s*[A-Z_]+=")

def lesson_order():
    z = yaml.safe_load((ROOT / "zones.yml").read_text())
    order = list(z["trunk_order"]) + [q for b in z["branches"] for q in b.get("entry", [])]
    files = {p.parent.name + "-" + p.stem: p for p in (ROOT / "zones").glob("*/*.qmd")}
    rest = sorted(k for k in files if k not in order)
    return [(q, files[q]) for q in order + rest if q in files]

def commands(text):
    """First word of every command in bash fences. Skips heredoc bodies, comments, continuation lines and
    lines inside a multi-line quote (an awk program, for example)."""
    out, fence, heredoc, quote, cont = [], None, None, None, False
    for n, line in enumerate(text.splitlines(), 1):
        m = re.match(r"\s*```(\w*)", line)
        if m:
            fence = None if fence is not None else (m.group(1) or "plain")
            heredoc = quote = None; cont = False; continue
        if fence not in ("bash", "sh", "shell"): continue
        s = line.strip()
        if heredoc:
            if s == heredoc: heredoc = None
            continue
        was_quoted, was_cont = quote is not None, cont
        for ch in re.sub(r"\\.", "", s):
            if quote is None and ch in "'\"": quote = ch
            elif quote == ch: quote = None
        cont = s.endswith("\\")
        if was_quoted or was_cont or not s or s.startswith("#"): continue
        h = re.search(r"<<-?\s*'?(\w+)'?", s)
        if h: heredoc = h.group(1)
        s = re.sub(r"'[^']*'|\"[^\"]*\"", "''", s)  # quoted text may hold | or ; that are not shell operators
        s = re.split(r"\s#\s", s)[0]
        for seg in re.split(r"\||;|&&|\|\|", re.sub(r"^\$ ", "", s)):
            toks = [x for x in seg.strip().split() if not re.match(r"\w+=", x)]
            if toks and re.match(r"^[a-z][\w.+-]*$", toks[0]): out.append((n, toks[0]))
    return out

def main():
    subprocess.run(["docker", "build", "-q", "-t", IMAGE, "-"], input=DOCKERFILE, text=True, check=True, capture_output=True)
    order = lesson_order()
    pos = {q: i for i, (q, _) in enumerate(order)}
    wanted = {}
    for q, f in order:
        for n, c in commands(f.read_text()):
            if c in SHELL_WORDS or c in BY_DESIGN: continue
            if c in INSTALLED and pos[q] >= pos.get(INSTALLED[c], 0): continue
            wanted.setdefault(c, []).append((q, n))
    names = sorted(wanted)
    r = subprocess.run(["docker", "run", "--rm", IMAGE, "bash", "-c",
                        'for c in "$@"; do command -v "$c" >/dev/null || echo "$c"; done', "_", *names],
                       capture_output=True, text=True, check=True)
    missing = r.stdout.split()
    errs = 0
    for c in missing:
        for q, n in wanted[c][:3]:
            print(f"ERROR {q}:{n}: '{c}' is not on a clean machine and is not installed by an earlier lesson"); errs += 1
    # The practice project builds with nothing but python3, git and coreutils.
    r = subprocess.run(["docker", "run", "--rm", "-v", f"{ROOT / 'exercises/scratch-project'}:/ex:ro", IMAGE, "bash", "-c",
                        "cp /ex/setup.sh ~ && cd ~ && bash setup.sh --reset --git >/dev/null && python3 ~/odyssey-scratch/project/gc.py ~/odyssey-scratch/project/tiny.fasta"],
                       capture_output=True, text=True)
    if r.returncode: print("ERROR setup.sh: fails on a clean machine:", r.stderr.strip()[-200:]); errs += 1
    print(f"clean machine: {len(names)} distinct commands checked, {errs} error(s)")
    return 1 if errs else 0

if __name__ == "__main__":
    sys.exit(main())
