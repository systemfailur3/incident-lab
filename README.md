# incident-lab
small service that breaks on purpose: metrics, logs, alerts and runbooks

## Deploy

```
pip install ansible-core
ansible-playbook -i ansible/inventory.ini ansible/deploy.yml
```

starts everything and fails if the app can't reach the db or /orders doesn't return 200
