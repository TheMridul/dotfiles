#!/bin/bash
# Runs on the box: remote.sh <worktree name> <subfolder> <command>
N=$1 SUB=$2 CMD=$3; cd "/work/$N/$SUB" || exit 97
export PATH=/usr/local/go/bin:$HOME/go/bin:/usr/local/bin:/usr/bin:/bin GOTOOLCHAIN=local GOFLAGS=-buildvcs=false
SLOTS=$(( $(nproc)/4 )); [ $SLOTS -ge 1 ] || SLOTS=1
export GOMAXPROCS=${GOMAXPROCS:-$(( $(nproc)/SLOTS + 2 ))}
if [ -n "$POSTGRES" ]; then
  exec 8>/work/pg.lock; flock 8; touch /work/ports
  P=$(awk -v n="$N" '$1==n{print $2}' /work/ports); [ -n "$P" ] || { P=$((56000+$(wc -l < /work/ports))); echo "$N $P" >> /work/ports; }
  export PGHOST=127.0.0.1 PGPORT=$P PGUSER=dev PGPASSWORD=dev
  if ! podman container inspect -f '{{.State.Running}}' "pg-$N" 2>/dev/null | grep -q true; then
    podman rm -f "pg-$N" >/dev/null 2>&1
    podman run -d --name "pg-$N" --network host ${PGCPUS:+--cpus $PGCPUS} --tmpfs /var/lib/postgresql:rw,size=6g \
      -e POSTGRES_USER=dev -e POSTGRES_PASSWORD=dev -e POSTGRES_DB=dev "docker.io/library/postgres:$POSTGRES-alpine" \
      -c port=$P -c listen_addresses=127.0.0.1 -c max_connections=400 -c fsync=${PGFSYNC:-off} -c shared_preload_libraries=pg_stat_statements $PGARGS 8>&- >/dev/null
    for i in $(seq 60); do pg_isready -q -d dev && sleep 1 && pg_isready -q -d dev && break; sleep 0.5; done
  fi
  flock -u 8; exec 8>&-
  psql -qAt -d dev -c 'select 1' >/dev/null 2>&1 || { echo "box: Postgres for $N did not start:" >&2; podman logs "pg-$N" 2>&1 | tail -5 >&2; exit 96; }
  [ -z "$DB_NAME" ] || psql -qAt -d dev -c "create database \"$DB_NAME\"" >/dev/null 2>&1
  export PGDATABASE=${DB_NAME:-dev} DB_HOST=127.0.0.1 DB_PORT=$P DB_USER=dev DB_PASSWORD=dev DB_NAME=${DB_NAME:-dev} DB_SSL=disable
  export DATABASE_URL="postgres://dev:dev@127.0.0.1:$P/$DB_NAME?sslmode=disable"
fi
# One slot per four CPUs. ALONE=1 takes every slot, for a measurement on a quiet box.
if [ -n "$ALONE" ]; then for i in $(seq $SLOTS); do eval "exec $((20+i))>/work/slot$i; flock $((20+i))"; done
else while :; do for i in $(seq $SLOTS); do exec 9>/work/slot$i; flock -n 9 && break 2; exec 9>&-; done; sleep 1; done; fi
# The command must not inherit the slot files: a container it starts would keep the slot for good.
eval "bash -c \"\$CMD\" 9>&- $(for i in $(seq $SLOTS); do echo "$((20+i))>&-"; done)"
