#!/usr/bin/env bash
# service_env.sh — what install-production.sh does to the service's environment
# file, and the timers it may enable (slice 180 D12).
#
# Source it, then:
#   service_env_missing <service-env> <checkout-env>
#     Prints the names of the copied keys that have a value in neither file.
#     Reads only.
#   service_env_update <service-env> <checkout-env> <owner> <group>
#     Copies each copied key the service's file has no value for from the
#     checkout's, deletes the settings the code refuses, and leaves the file
#     <owner>:<group> mode 0640. Prints one line per kind. A key that has a
#     value keeps it. Returns 1 when a key is missing or a write fails.
#   known_timer <name> <unit...>
#     Succeeds when <name> is a timer among the units.
#   enable_timers <timer...>
#     Enables and starts each one. An enabled timer passes.
#
# Names are printed, values never.

# shellcheck source=SCRIPTDIR/env_add_keys.sh
. "$(dirname "${BASH_SOURCE[0]}")/env_add_keys.sh"
# shellcheck source=SCRIPTDIR/env_value.sh
. "$(dirname "${BASH_SOURCE[0]}")/env_value.sh"

# What the minute pass needs to fetch, and the nightly check to judge by.
SERVICE_ENV_COPIED_KEYS=(MT_ALPACA_API_KEY MT_ALPACA_API_SECRET MT_POLYGON_API_KEY)
# Must match REMOVED_SETTINGS in src/manta_trading/config/__init__.py, which
# stops every command while one of them is set; a test holds the two together.
SERVICE_ENV_REMOVED_KEYS=(
  MT_MINUTE_FIRING_DAYS MT_MINUTE_HISTORY_START MT_MINUTE_PROVIDER
)

_service_env_value() {
  [ -f "$1" ] || return 0
  env_value "$1" "$2"
}

service_env_missing() {
  local key
  for key in "${SERVICE_ENV_COPIED_KEYS[@]}"; do
    if [ -z "$(_service_env_value "$1" "$key")$(_service_env_value "$2" "$key")" ]
    then echo "$key"; fi
  done
}

service_env_update() {
  local file="$1" checkout="$2" owner="$3" group="$4" key value removed copied=()
  for key in "${SERVICE_ENV_COPIED_KEYS[@]}"; do
    [ -z "$(_service_env_value "$file" "$key")" ] || continue
    value="$(_service_env_value "$checkout" "$key")"
    [ -n "$value" ] || { echo "$key has no value in $checkout" >&2; return 1; }
    # Not env_add_keys, which would leave an empty `KEY=` line as it is.
    env_set_key "$file" "$owner" "$key=$value" > /dev/null || return 1
    copied+=("$key")
  done
  removed="$(env_remove_keys "$file" "$owner" "${SERVICE_ENV_REMOVED_KEYS[@]}")" \
    || return 1
  chown "$owner:$group" "$file" && chmod 0640 "$file" || return 1
  echo "keys copied from $checkout: ${copied[*]:-none}"
  echo "settings deleted: ${removed:-none}"
}

known_timer() {
  local name="$1" unit; shift
  [[ $name == *.timer ]] || return 1
  for unit in "$@"; do
    [ "$unit" != "$name" ] || return 0
  done
  return 1
}

enable_timers() {
  local timer
  for timer in "$@"; do
    systemctl enable --now "$timer" || return 1
    echo "enabled and started $timer"
  done
}
