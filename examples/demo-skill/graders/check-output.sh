#!/usr/bin/env bash
set -euo pipefail

passed=0
total=3

if [ -f output.md ]; then
  passed=$((passed + 1))
  c1_pass=true
  c1_msg="output.md exists"
else
  c1_pass=false
  c1_msg="output.md was not created"
fi

if [ -f assets/output-template.md ]; then
  c2_pass=true
  c2_msg="template file exists in eval workspace"
  passed=$((passed + 1))
else
  c2_pass=false
  c2_msg="template file is missing from eval workspace"
fi

if [ -f output.md ] && [ -s output.md ]; then
  c3_pass=true
  c3_msg="output.md is non-empty"
  passed=$((passed + 1))
else
  c3_pass=false
  c3_msg="output.md is empty"
fi

score=$(awk "BEGIN {printf \"%.2f\", $passed/$total}")
echo "{\"score\":$score,\"details\":\"$passed/$total checks passed\",\"checks\":[{\"name\":\"output-file\",\"passed\":$c1_pass,\"message\":\"$c1_msg\"},{\"name\":\"template-file\",\"passed\":$c2_pass,\"message\":\"$c2_msg\"},{\"name\":\"non-empty-output\",\"passed\":$c3_pass,\"message\":\"$c3_msg\"}]}"
