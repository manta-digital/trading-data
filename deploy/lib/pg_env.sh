#!/usr/bin/env bash
# pg_env.sh — hand a database URL to libpq through PG* variables, so that no
# connection string (and so no password) appears in a process's argv (slice 925,
# issue #85).
#
# Source it, then: pg_env_export <url>. For a postgresql:// or postgres:// URL
# `user[:password]@host[:port]/database[?sslmode=mode]` it exports PGHOST,
# PGPORT, PGUSER, PGPASSWORD, PGDATABASE and PGSSLMODE. A part the URL does not
# carry (port, password, sslmode) is left unset, never guessed, and a value
# inherited from the caller's environment is dropped. Anything else returns 1,
# exports nothing, and prints a message that never includes any part of the URL.
#
# pg_env_load <env-file> <KEY> does the same for the URL an env file holds under
# KEY. It reads it with env_value, so source env_value.sh as well.
#
# pg_env_with_password <url> <password> prints the URL with that password in
# place of its own (or added), every other part as written. The password must be
# letters and digits, so it needs no percent-encoding.

_pg_env_refuse() {
  echo "error: database URL not usable: $1" >&2
  return 1
}

# _pg_env_decode <text>: percent-decode into PG_ENV_DECODED (a variable, not
# stdout, so that trailing newlines survive).
_pg_env_decode() {
  local rest="$1" out="" char hex
  while [ -n "$rest" ]; do
    char="${rest:0:1}"
    if [ "$char" = "%" ]; then
      hex="${rest:1:2}"
      [[ $hex =~ ^[0-9A-Fa-f]{2}$ && $hex != 00 ]] || return 1
      printf -v char '%b' "\\x$hex"
      rest="${rest:3}"
    else
      rest="${rest:1}"
    fi
    out+="$char"
  done
  PG_ENV_DECODED="$out"
}

pg_env_export() {
  local url="${1:-}" rest authority tail="" query="" userinfo hostport param
  local user password="" host port="" database sslmode=""
  [[ $url =~ ^postgres(ql)?://(.*)$ ]] \
    || { _pg_env_refuse "the scheme is not postgresql:// or postgres://"; return 1; }
  rest="${BASH_REMATCH[2]}"
  if [[ $rest == *\?* ]]; then query="${rest#*\?}"; rest="${rest%%\?*}"; fi
  authority="${rest%%/*}"
  if [[ $rest == */* ]]; then tail="${rest#*/}"; fi

  [[ $authority == *@* ]] || { _pg_env_refuse "it names no user"; return 1; }
  userinfo="${authority%@*}"
  hostport="${authority##*@}"
  user="${userinfo%%:*}"
  if [[ $userinfo == *:* ]]; then password="${userinfo#*:}"; fi
  if [[ $hostport =~ ^\[([^]]+)\](:([0-9]+))?$ ]] \
    || [[ $hostport =~ ^([^]:[]+)(:([0-9]+))?$ ]]; then
    host="${BASH_REMATCH[1]}"
    port="${BASH_REMATCH[3]}"
  else
    _pg_env_refuse "the host and port cannot be read"
    return 1
  fi
  [ -n "$user" ] || { _pg_env_refuse "it names no user"; return 1; }
  [[ -n $tail && $tail != */* ]] \
    || { _pg_env_refuse "it names no single database"; return 1; }

  while [ -n "$query" ]; do
    param="${query%%&*}"
    if [[ $query == *\&* ]]; then query="${query#*&}"; else query=""; fi
    [ -n "$param" ] || continue
    [[ $param =~ ^sslmode=([a-z-]+)$ ]] \
      || { _pg_env_refuse "only the sslmode query parameter is accepted"; return 1; }
    sslmode="${BASH_REMATCH[1]}"
  done

  local bad="a percent escape is malformed"
  _pg_env_decode "$user" || { _pg_env_refuse "$bad"; return 1; }
  user="$PG_ENV_DECODED"
  _pg_env_decode "$password" || { _pg_env_refuse "$bad"; return 1; }
  password="$PG_ENV_DECODED"
  _pg_env_decode "$host" || { _pg_env_refuse "$bad"; return 1; }
  host="$PG_ENV_DECODED"
  _pg_env_decode "$tail" || { _pg_env_refuse "$bad"; return 1; }
  database="$PG_ENV_DECODED"
  unset PG_ENV_DECODED

  unset PGHOST PGPORT PGUSER PGPASSWORD PGDATABASE PGSSLMODE
  export PGHOST="$host" PGUSER="$user" PGDATABASE="$database"
  if [ -n "$port" ]; then export PGPORT="$port"; fi
  if [ -n "$password" ]; then export PGPASSWORD="$password"; fi
  if [ -n "$sslmode" ]; then export PGSSLMODE="$sslmode"; fi
}

pg_env_load() {
  local url
  url="$(env_value "$1" "$2")"
  if [ -z "$url" ]; then
    echo "error: $2 not in $1" >&2
    return 1
  fi
  pg_env_export "$url"
}

pg_env_with_password() {
  local scheme authority rest
  [[ ${1:-} =~ ^(postgres(ql)?://)([^/?]*)(.*)$ ]] \
    || { _pg_env_refuse "the scheme is not postgresql:// or postgres://"; return 1; }
  scheme="${BASH_REMATCH[1]}"; authority="${BASH_REMATCH[3]}"; rest="${BASH_REMATCH[4]}"
  [[ $authority == *@* ]] || { _pg_env_refuse "it names no user"; return 1; }
  [[ ${2:-} =~ ^[A-Za-z0-9]+$ ]] \
    || { _pg_env_refuse "the new password is not letters and digits"; return 1; }
  local userinfo="${authority%@*}"
  printf '%s%s:%s@%s%s\n' "$scheme" "${userinfo%%:*}" "$2" "${authority##*@}" "$rest"
}
