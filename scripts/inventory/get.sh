#!/bin/bash
# usage: get.sh name file url [accept]
D=work/04-general-ontologies/dl/$1; mkdir -p "$D"
code=$(curl -sSL -m 60 -A "generic-research-fetch/1.0 (automated AI client)" ${4:+-H "Accept: $4"} -o "$D/$2" -w '%{http_code} %{size_download} %{url_effective}' "$3" 2>&1 | tail -1)
echo "$1 $2 $code"
