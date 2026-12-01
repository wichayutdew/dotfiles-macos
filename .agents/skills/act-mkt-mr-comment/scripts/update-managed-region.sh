#!/usr/bin/env bash
set -euo pipefail
helper_dir=$(cd "$(dirname "$0")" && pwd)
kind=${1:?}; host=${2:?}; project=${3:?}; iid=${4:?}; content=${5:?}; shift 5
dry=
heading=
while [ "$#" -gt 0 ]; do
  case "$1" in
    --dry-run) dry=1; shift ;;
    --under-heading)
      [ -n "${2:-}" ] || { echo "missing test section heading" >&2; exit 3; }
      heading=$2; shift 2 ;;
    *) echo "unknown option: $1" >&2; exit 3 ;;
  esac
done
S='<!-- ai-only-start -->'; E='<!-- ai-only-end -->'
if [ "$kind" = gitlab ]; then
  pid=$(jq -rn --arg p "$project" '$p|@uri'); url="projects/$pid/merge_requests/$iid"
  get() { python3 "$helper_dir/host_cli.py" gitlab "$host" "$url"; }
  st=$(get | jq -r .state); [ "$st" = opened ] || { echo "MR is $st" >&2; exit 11; }
  desc() { get | jq -j '.description // ""'; }
  put() { jq -Rs '{description:.}' | python3 "$helper_dir/host_cli.py" gitlab "$host" -X PUT "$url" -H 'Content-Type: application/json' --input - >/dev/null; }
else
  url="repos/$project/pulls/$iid"
  get() { python3 "$helper_dir/host_cli.py" github "$host" "$url"; }
  st=$(get | jq -r 'if .merged then "merged" else .state end'); [ "$st" = open ] || { echo "PR is $st" >&2; exit 11; }
  desc() { get | jq -j '.body // ""'; }
  put() { jq -Rs '{body:.}' | python3 "$helper_dir/host_cli.py" github "$host" -X PATCH "$url" --input - >/dev/null; }
fi
if ! before=$(desc && printf x); then
  echo "description unavailable" >&2; exit 3
fi
before=${before%x}
if ! after=$(jq -n -j --arg b "$before" --arg s "$S" --arg e "$E" --arg heading "$heading" --rawfile c "$content" '
  def count($marker): if . == "" then 0 else split($marker) | length - 1 end;
  ($b | count($s)) as $ns | ($b | count($e)) as $ne |
  if $ns == 0 and $ne == 0 then
    ($s + "\n" + $c + (if $c | endswith("\n") then "" else "\n" end) + $e + "\n") as $region |
    if $heading == "" then
      $b + (if $b == "" then "" else "\n\n" end) + $region
    else
      ($b | split("\n")) as $lines |
      [$lines | to_entries[] | select((.value | rtrimstr("\r")) == $heading) | .key] as $matches |
      if ($matches | length) != 1 then error("missing or ambiguous heading")
      else
        ($matches[0] + 1) as $after |
        ($lines[:$after] | join("\n")) + "\n\n" + $region + "\n" + ($lines[$after:] | join("\n"))
      end
    end
  elif $ns == 1 and $ne == 1 then
    [$b | match("(?m)^" + $s + "\\r?$"; "g")] as $starts |
    [$b | match("(?m)^" + $e + "\\r?$"; "g")] as $ends |
    if ($starts | length) != 1 or ($ends | length) != 1 or
       $starts[0].offset >= $ends[0].offset or
       $b[($starts[0].offset + $starts[0].length):($starts[0].offset + $starts[0].length + 1)] != "\n"
    then error("malformed markers")
    else
      $b[:($starts[0].offset + $starts[0].length + 1)] + $c +
      (if $c | endswith("\n") then "" else "\n" end) +
      $b[$ends[0].offset:]
    end
  else error("malformed markers") end | . + "x"
'); then
  echo "unsafe marker placement or unreadable content" >&2; exit 3
fi
after=${after%x}
changed=$([ "$before" = "$after" ] && echo false || echo true)
if [ "$changed" = true ] && [ -z "$dry" ]; then
  printf '%s' "$after" | put
  if ! back=$(desc && printf x); then
    echo "readback unavailable" >&2; exit 4
  fi
  back=${back%x}
  [ "$back" = "$after" ] || { echo "readback differs from written description" >&2; exit 4; }
fi
jq -n --arg b "$before" --arg a "$after" --argjson c "$changed" '{before:$b, after:$a, changed:$c}'
