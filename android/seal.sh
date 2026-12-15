#!/usr/bin/env bash
set -euo pipefail
umask 077
state=$(realpath "${1:?Pass the key directory}")
lib=$(realpath "${2:?Pass the DADFLIX export directory}")
cd "$(dirname "$0")/.."
case "$state/" in "$PWD/"*) exit 1;; esac
test -f "$state/catalog.pem"
test ! -L "$lib/catalog.json"
test ! -e "$lib/catalog.sig"
python3 -B dadflix.py verify "$lib"
sig=$(mktemp "$lib/signature.XXXXXX")
openssl dgst -sha256 -sign "$state/catalog.pem" -out "$sig" "$lib/catalog.json"
openssl dgst -sha256 -verify <(openssl pkey -in "$state/catalog.pem" -pubout) -signature "$sig" "$lib/catalog.json"
mv -n "$sig" "$lib/catalog.sig"
