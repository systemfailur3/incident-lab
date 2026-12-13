# Runbook: database down

## Symptoms
- Users get HTTP 500 on /orders
- App logs: `psycopg.OperationalError: failed to resolve host 'db'`
- Grafana "Error rate" jumps (stuck around 78% in the drill, see notes)
- `docker compose ps`: db is missing or exited, app shows (unhealthy)

## Check
1. `docker compose ps` - is the db container running?
2. `docker compose logs db --tail 50` - did it crash or was it stopped?
3. `docker compose logs app --tail 20` - "failed to resolve host" means the db
   container is gone, "connection refused" means it is up but not accepting connections

## Fix
1. `docker compose start db` (or redeploy everything:
   `ansible-playbook -i ansible/inventory.ini ansible/deploy.yml`)
2. Wait for `docker compose ps` to show db as (healthy)
3. Confirm with `curl -s -o /dev/null -w "%{http_code}\n" localhost:8080/orders` -> 200
4. Watch the Error rate panel go back down

## Notes from the drill (2026-12-11)
- App /health did not check the database, so Docker kept reporting the app as
  healthy during the outage. Fixed (2026-12-13): /ready runs `SELECT 1` and the
  app healthcheck uses it. Re-tested: db stopped -> app (unhealthy) within 30 s,
  db started -> back to (healthy).
- Error rate is diluted by /health and /metrics requests (both return 200).
  TODO: exclude them from the query.
- Recovery: db container started at 03:46:45 UTC, first 200 on /orders at
  03:46:46 UTC (under 1 s). Measured with
  `docker inspect -f '{{.State.StartedAt}}' incident-lab-db-1` and
  `docker compose logs -t --no-log-prefix app | grep '/orders' | grep ' 200'`
