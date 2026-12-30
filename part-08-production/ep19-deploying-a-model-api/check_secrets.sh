#!/bin/sh
# Fail if the staged or unstaged diff adds anything that looks like a key.
if git diff HEAD | grep -nE '^\+.*sk-ant-'; then
  echo "BLOCKED: a key-like string is in the diff"; exit 1
fi
echo "no key-like strings in the diff"
