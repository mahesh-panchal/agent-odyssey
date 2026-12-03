#!/usr/bin/env bash
# Builds ~/odyssey-scratch/slurm: fake squeue and scancel commands and a project with the
# permission rules from the Jobs, Not Jam quest. The fake scancel cancels nothing. It
# prints its arguments and appends them to ~/odyssey-scratch/slurm/scancel.log.
set -euo pipefail
ROOT="$HOME/odyssey-scratch/slurm"
rm -rf "$ROOT"
mkdir -p "$ROOT/bin" "$ROOT/project/.claude"

cat > "$ROOT/bin/squeue" <<'EOF'
#!/bin/sh
printf 'JOBID NAME STATE\n101 align-s1 RUNNING\n102 align-s2 PENDING\n'
EOF

cat > "$ROOT/bin/scancel" <<'EOF'
#!/bin/sh
echo "FAKE scancel $*" | tee -a "$(dirname "$0")/../scancel.log"
EOF
chmod +x "$ROOT/bin/squeue" "$ROOT/bin/scancel"

cat > "$ROOT/project/.claude/settings.local.json" <<'EOF'
{
  "permissions": {
    "allow": ["Bash(squeue *)"],
    "ask":   ["Bash(scancel *)"],
    "deny":  ["Bash(scancel -u *)", "Bash(scancel --user*)", "Bash(scancel --me*)"]
  }
}
EOF
echo "Built $ROOT. Next: cd $ROOT/project; export PATH=$ROOT/bin:\$PATH; claude"
