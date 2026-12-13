#!/usr/bin/env bash
set -euo pipefail
umask 022

state=/var/lib/amintronics-deploy
repo="$state/site.git"
releases=/opt/caddy/conf/amintronics-public/releases

if [[ $# -ne 1 || ! "$1" =~ ^[0-9a-f]{40}$ ]]; then
    echo 'Expected a Git commit SHA.' >&2
    exit 2
fi
expected=$1

# Serialize release changes across workflow runs.
exec 9>"$state/deploy.lock"
flock 9

git --git-dir="$repo" fetch --quiet --no-tags --depth=1 origin '+refs/heads/main:refs/remotes/origin/main'
revision=$(git --git-dir="$repo" rev-parse 'refs/remotes/origin/main^{commit}')
if [[ "$revision" != "$expected" ]]; then
    echo "The current main commit is $revision, superseding $expected." >&2
    exit 1
fi
previous=$(readlink "$releases/current" || true)
if [[ "$previous" == "$revision" ]]; then
    exit 0
fi

# Caddy should serve ordinary files only. A link could escape the document root.
tree="$revision:public"
git --git-dir="$repo" cat-file -e "$tree/index.html"
modes=$(git --git-dir="$repo" ls-tree -r --format='%(objectmode)' "$tree" | sort -u)
if grep -qvE '^(100644|100755)$' <<< "$modes"; then
    echo 'public/ contains a symlink, submodule, or unsupported entry' >&2
    exit 1
fi

stage=$(mktemp -d "$releases/.stage.XXXXXXXX")
trap 'rm -rf -- "$stage"' EXIT
if [[ ! -d "$releases/$revision" ]]; then
    mkdir "$stage/site"
    git --git-dir="$repo" archive --format=tar "$tree" | tar -x -C "$stage/site" --no-same-owner
    test -s "$stage/site/index.html"
    chmod -R u=rwX,go=rX "$stage/site"
    mv -- "$stage/site" "$releases/$revision"
fi
ln -s "$revision" "$stage/current"
mv -Tf -- "$stage/current" "$releases/current"
echo "Published $revision"

# Keep the current and previous release. Ignore other files in the directory.
for release in "$releases"/*; do
    name=${release##*/}
    if [[ "$name" =~ ^[0-9a-f]{40}$ && "$name" != "$revision" && "$name" != "$previous" ]]; then
        rm -rf -- "$release"
    fi
done
