# Why ts-auth-service has no edge in graph v1 (read-only)

Script `scripts/diagnose_edges.py`, one case
(`re2tt_ts-auth-service_disk_1`, pre-window, 340,143 spans). Structure only;
no rule, graph or result changed.

## Output

```
re2tt_ts-auth-service_disk_1 ts-auth-service ts-user-service ts-order-service
case=re2tt_ts-auth-service_disk_1 pre-window spans=340143
[ts-auth-service] spans=4579
    no parent id=917 parent id present=3662 parent found in file=3662
    parent services: [{'parent_service': 'ts-auth-service', 'count_all': 3662}]
    operations: [{'operationName': 'find ts-auth-mongo.user', 'count_all': 1832}, {'operationName': 'UserRepository.findByUsername', 'count_all': 1832}, {'operationName': 'POST /api/v1/users/login', 'count_all': 915}]
    child services: [{'serviceName': 'ts-auth-service', 'count_all': 3662}]
[ts-user-service] spans=258
    no parent id=0 parent id present=258 parent found in file=258
    parent services: [{'parent_service': 'ts-user-service', 'count_all': 172}, {'parent_service': 'ts-preserve-service', 'count_all': 50}, {'parent_service': 'ts-preserve-other-service', 'count_all': 36}]
    operations: [{'operationName': 'GET /api/v1/userservice/users/id/{userId}', 'count_all': 86}, {'operationName': 'UserRepository.findByUserId', 'count_all': 86}, {'operationName': 'find ts-user-mongo.user', 'count_all': 86}]
    child services: [{'serviceName': 'ts-user-service', 'count_all': 172}]
[ts-order-service] spans=6771
    no parent id=104 parent id present=6667 parent found in file=6667
    parent services: [{'parent_service': 'ts-order-service', 'count_all': 4595}, {'parent_service': 'ts-seat-service', 'count_all': 1254}, {'parent_service': 'ts-travel-service', 'count_all': 602}, {'parent_service': 'ts-security-service', 'count_all': 87}, {'parent_service': 'ts-inside-payment-service', 'count_all': 79}]
    operations: [{'operationName': 'find ts.orders', 'count_all': 2171}, {'operationName': 'OrderRepository.findByTravelDateAndTrainNumber', 'count_all': 1856}, {'operationName': 'POST /api/v1/orderservice/order/tickets', 'count_all': 1254}, {'operationName': 'GET /api/v1/orderservice/order/{travelDate}/{trainNumber}', 'count_all': 602}, {'operationName': 'OrderRepository.findByAccountId', 'count_all': 236}]
    child services: [{'serviceName': 'ts-order-service', 'count_all': 4595}, {'serviceName': 'ts-station-service', 'count_all': 99}]
```

## Notes

- Observation: of 4,579 auth spans, 3,662 have an auth span as parent (the
  service's own repository and database operations) and 917 have no parent
  (915 are `POST /api/v1/users/login`, i.e. requests from outside the traced
  services).
- Observation: auth's only dependency is its own database; the database call
  is recorded as an auth span, and databases are not graph nodes (graph rule).
- Observation: `ts-user-service` and `ts-order-service` have parents in other
  services, auth has none.
- Interpretation: the graph shows the service-to-service calls visible in
  traces correctly; auth is an entry point with a hidden dependency (its
  database). It is not an error of the graph build. Other cases were not
  checked.
- Consequence: G cannot help for services whose relations are not visible
  in traces, and displaces them in B3 (six auth validation cases).
- Decision: graph v1 and the RCA rules are not changed; no post-hoc variant
  is run. RCA v1 is frozen with B3 as defined (negative result on validation).