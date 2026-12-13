# incident-lab
small service that breaks on purpose: metrics, logs, alerts and runbooks

## Deploy

```
pip install ansible-core
ansible-playbook -i ansible/inventory.ini ansible/deploy.yml
```

Builds and starts the stack, then waits until `/ready` passes (app can reach the db) and `/orders` returns 200 through nginx. Fails if the stack does not come up.
