#!/usr/bin/env bash
# Fresh isolated Oracle DB, no permanent database or cloud account required.
set -euo pipefail
cd "$(dirname "$0")/.."
name="campusledger-oracle-$$"
mkdir -p evidence
trap 'docker rm -f "$name" >/dev/null 2>&1 || true' EXIT
docker run -d --name "$name" -e ORACLE_PASSWORD=TemporarySysPass123 -e APP_USER=campusledger -e APP_USER_PASSWORD=TemporaryAppPass123 gvenzl/oracle-free:23.26.3-faststart >/dev/null
ready=0
for i in $(seq 1 120); do
  if docker exec "$name" healthcheck.sh >/dev/null 2>&1; then ready=1; break; fi
  sleep 5
done
if [[ $ready != 1 ]]; then docker logs "$name"; exit 1; fi
docker cp sql "$name:/tmp/campusledger-sql"
docker exec -i "$name" sqlplus -L -s 'campusledger/TemporaryAppPass123@//localhost:1521/FREEPDB1' @/tmp/campusledger-sql/run_all.sql | tee evidence/oracle-native.txt
grep -F 'CAMPUSLEDGER_ORACLE_ALL_CHECKS_PASSED' evidence/oracle-native.txt
