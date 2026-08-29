#!/bin/zsh
set -euo pipefail

service="skillhub.cn.community-publisher"
account="${ACADEMIC_SKILL_KEYCHAIN_ACCOUNT:-academic-research-skills}"
script_dir="${0:A:h}"
product_root="${script_dir:h:h}"
package_root="${ACADEMIC_SKILL_CHANNEL_PACKAGES:-$product_root/channel-packages}"
skillhub_bin="${SKILLHUB_BIN:-$(command -v skillhub || true)}"

if [[ -z "$skillhub_bin" || ! -x "$skillhub_bin" ]]; then
  print -u2 "skillhub CLI not found on PATH; set SKILLHUB_BIN explicitly"
  exit 5
fi
if [[ $# -lt 2 ]]; then
  print -u2 "usage: $0 --dry-run|--publish /absolute/channel-package/path"
  exit 2
fi

mode="$1"
candidate="${2:A}"
version="1.1.0"

if [[ "$mode" == "--dry-run" ]]; then
  [[ -d "$candidate" || "$candidate" == *.zip ]] || { print -u2 "invalid dry-run candidate"; exit 2; }
  exec "$skillhub_bin" --skip-self-upgrade publish "$candidate" --dry-run --json
fi
if [[ "$mode" != "--publish" ]]; then
  print -u2 "mode must be --dry-run or --publish"
  exit 2
fi

live_root="${package_root:A}/zips/skillhub"
[[ "$candidate" == "$live_root"/*.zip ]] || {
  print -u2 "live publish candidate must be an allowlisted SkillHub ZIP"; exit 3;
}
filename="${candidate:t}"
skill_id="${filename%-${version}.zip}"
[[ "$skill_id" != "$filename" && "$skill_id" =~ '^[a-z0-9]+(-[a-z0-9]+)*$' ]] || {
  print -u2 "candidate filename does not bind skill_id and version"; exit 3;
}

package_sha="$(shasum -a 256 "$candidate" | awk '{print $1}')"
expected_sha="$(python3 - "$package_root/package_hashes.json" "zips/skillhub/$filename" <<'PY'
import json, sys
items=json.load(open(sys.argv[1], encoding='utf-8'))
print(next((item['sha256'] for item in items if item['path']==sys.argv[2]), ''))
PY
)"
[[ -n "$expected_sha" && "$package_sha" == "$expected_sha" ]] || {
  print -u2 "candidate hash does not match channel registry"; exit 3;
}

state_dir="$package_root/publish-state"
state_file="$state_dir/${package_sha}.used"
[[ ! -e "$state_file" ]] || { print -u2 "confirmation already consumed for this package"; exit 3; }
expected="PUBLISH ${skill_id} ${version} ${package_sha}"
[[ "${ACADEMIC_SKILL_PUBLISH_CONFIRM:-}" == "$expected" ]] || {
  print -u2 "live publish blocked: package-bound action-time confirmation is absent"
  print -u2 "required confirmation summary: $expected"
  exit 3
}

token="$(security find-generic-password -a "$account" -s "$service" -w)"
trap 'unset token SKILLHUB_TOKEN ACADEMIC_SKILL_PUBLISH_CONFIRM' EXIT INT TERM
[[ "$token" == skh_* ]] || {
  print -u2 "Keychain item is not a community publisher token"; exit 4;
}

result="$(SKILLHUB_TOKEN="$token" "$skillhub_bin" --skip-self-upgrade publish "$candidate" --version "$version" --json)"
mkdir -p "$state_dir"
print -r -- "${skill_id} ${version} ${package_sha}" > "$state_file"
print -r -- "$result"
