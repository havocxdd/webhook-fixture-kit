# Terminal demonstration

Executed locally against the included synthetic webhook payload.

```console
$ webhook-fixture-kit verify fixture.json examples/rules.json
PASS rule 1 /request/method
PASS rule 2 /request/body/event
PASS rule 3 /request/body/data/amount
PASS rule 4 /request/body/data/email
PASS rule 5 /request/headers/authorization
5/5 passed
```
