#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$REPO_DIR"

REMOTE=${1:-origin}
BRANCH=${2:-main}

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "Not a git repository: $REPO_DIR"
  exit 1
fi

if ! git remote get-url "$REMOTE" >/dev/null 2>&1; then
  echo "Remote '$REMOTE' not found."
  exit 1
fi

echo "Fetching $REMOTE/$BRANCH..."
git fetch "$REMOTE" "$BRANCH" --quiet || { echo "Fetch failed"; exit 1; }

TMP_REMOTE=$(mktemp)
TMP_LOCAL=$(mktemp)
TMP_DIFF=$(mktemp)

git ls-tree -r --name-only "$REMOTE/$BRANCH" | sort > "$TMP_REMOTE"
git ls-files | sort > "$TMP_LOCAL"

comm -23 "$TMP_REMOTE" "$TMP_LOCAL" > "$TMP_DIFF"

if [ ! -s "$TMP_DIFF" ]; then
  echo "No remote-only files found on ${REMOTE}/${BRANCH}."
  rm -f "$TMP_REMOTE" "$TMP_LOCAL" "$TMP_DIFF"
  exit 0
fi

echo "Remote-only files (in ${REMOTE}/${BRANCH} but not local):"
nl -ba "$TMP_DIFF"
echo

read -r -p "Proceed interactively to remove these files from remote? (y/N) " CONF
if [[ "$CONF" != "y" && "$CONF" != "Y" ]]; then
  echo "Aborted."
  rm -f "$TMP_REMOTE" "$TMP_LOCAL" "$TMP_DIFF"
  exit 0
fi

while IFS= read -r file; do
  echo
  read -r -p "Remove '$file' from repo and push deletion? (y/N/c=cancel) " ans
  case "$ans" in
    y|Y)
      git rm --ignore-unmatch -- "$file" || echo "git rm failed or file already removed: $file"
      git commit -m "Remove remote-only file: $file" --quiet || echo "No changes to commit."
      git push "$REMOTE" "HEAD:$BRANCH"
      echo "Removed and pushed: $file"
      ;;
    c|C)
      echo "Cancelled by user."
      break
      ;;
    *)
      echo "Skipped: $file"
      ;;
  esac
done < "$TMP_DIFF"

rm -f "$TMP_REMOTE" "$TMP_LOCAL" "$TMP_DIFF"
echo "Done."
