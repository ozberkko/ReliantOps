# RE2-TT service names v1

Name-only comparison across metrics, traces and logs, produced by
`scripts/compare_service_names.py` on all 90 local cases (including
test-split cases; names only, no metric values, scores or results).
Follows `service-identity-mapping-v0.md`: raw names are preserved and no
canonical identity is assigned without evidence.

## Output

```
metric prefixes=68 trace services=27 log containers=51
trace & metric: 27
trace only: []
metric only (41): ['ts-admin-order-service', 'ts-admin-route-service', 'ts-admin-user-service', 'ts-assurance-mongo', 'ts-auth-mongo', 'ts-avatar-service', 'ts-cancel-service', 'ts-config-mongo', 'ts-consign-mongo', 'ts-consign-price-mongo', 'ts-contacts-mongo', 'ts-execute-service', 'ts-food-map-mongo', 'ts-food-mongo', 'ts-food-mysql', 'ts-inside-payment-mongo', 'ts-news-service', 'ts-notification-mongo', 'ts-notification-service', 'ts-order-mongo', 'ts-order-other-mongo', 'ts-payment-mongo', 'ts-preserve-mongo', 'ts-preserve-other-mongo', 'ts-price-mongo', 'ts-rebook-service', 'ts-route-mongo', 'ts-route-plan-service', 'ts-security-mongo', 'ts-station-mongo', 'ts-ticket-office-mongo', 'ts-ticket-office-service', 'ts-train-mongo', 'ts-travel-mongo', 'ts-travel-plan-service', 'ts-travel2-mongo', 'ts-ui-dashboard', 'ts-user-mongo', 'ts-verification-code-service', 'ts-voucher-mysql', 'ts-voucher-service']
log & trace: 26; log & metric: 51
log only: []
```

## Record

| Field | Value |
|---|---|
| raw_service_name | as in the source (metric column prefix, `serviceName`, `container_name`) |
| canonical_service_id | not set |
| mapping_status | exact_name_match |
| evidence | every one of the 27 trace services and every one of the 51 log container names equals a metric column prefix, in all 90 cases |
| rationale | identical strings; no deployment configuration was checked |

## Observations

- 68 metric prefixes, 27 trace services, 51 log container names.
- 41 services appear in metrics only (databases such as `*-mongo`,
  `ts-food-mysql`, `ts-voucher-mysql`, and application services without
  traces such as `ts-ui-dashboard`).
- One of the 27 trace services never appears as a log container name.
- Single cases carry 20 or 21 trace services (inventory); these are subsets
  of the 27.
- The five fault-target services (auth, order, route, train, travel) are
  among the 27 trace services.

## Limits

String equality is not proof of identity. No cross-source mapping beyond
equal strings is claimed, and no RE2-OB name candidates apply here.