---
id: saved-list-csv-export
title: Export saved lists to CSV
status: in-review
owner: a.rao
reviewers: [k.menon, s.patil]
jira: STORE-1482
created: 2026-10-08
updated: 2026-10-08
supersedes: none
---

<!-- Calibration example for the create-spec skill. File: specs/saved-list-csv-export-spec.md. File paths and class names are illustrative. Omitted optional parts: Data Changes (the feature only reads data) and Changelog (no changes since the PR opened). -->

# Export saved lists to CSV

## Summary
Buyers can see saved lists on the storefront, but they cannot export them. This spec adds a CSV export of a saved list, with the price that the storefront shows to that buyer. Three enterprise accounts asked for this feature in Q3 (STORE-1482).

## Context
`SavedListController.getList` (storefront-api/src/main/java/com/unilog/lists/SavedListController.java) returns a saved list in pages of 50 items. `PriceService.resolve(customerId, itemId)` gets the customer price (the ERP price for one item and one customer account). It calls the ERP price endpoint with a timeout of 2 seconds. It keeps each price in a cache for 10 minutes.

No method gets prices for many items in one call. With a cold cache (no cache entries for the list), a list of 200 items needs 200 ERP calls.

## Requirements
### Functional
- **FR-1** If `lists.csvExport` is on, a user with read access MUST be able to export a saved list as CSV, as Interfaces specifies. Each export MUST write the `LIST_EXPORTED` audit event.
- **FR-2** Each row MUST show the customer price from `PriceService`. If the system cannot get a price, the price cells MUST be empty and the row MUST stay in the CSV.
- **FR-3** If the flag is on, the saved list page MUST show an Export button that downloads the CSV. If the export fails, the page MUST show the matching text from UI text.
### Non-Functional
- **NFR-1** The export of a list with 500 items MUST complete in less than 10 seconds at p95.

## Design
### Approach
The API gets an export endpoint that streams a CSV with batch-resolved prices, and the saved list page gets an Export button.

| Component | Owns | Does not own |
|---|---|---|
| Saved list page (storefront-web) | Export button, flag check, failure text | CSV content |
| `SavedListController` | Access check, flag check, size limit, CSV stream, audit event | Prices |
| `PriceService.resolveBatch` (new) | Parallel price lookup through the existing cache | The ERP call itself |

| # | Decision | Reason | Source |
|---|---|---|---|
| D1 | Stream the CSV to the response. | A list can have 1,000 items. Streaming keeps memory use constant. | Design |
| D2 | Get prices in parallel, with a maximum of 20 ERP calls at the same time. | A cold cache needs one ERP call for each item. [OPEN] The limit of 20 needs ERP confirmation. See OQ-2. | Design |
| D3 | A failed price gives empty cells. It does not fail the export. | One slow item must not block the whole list. | s.patil, 2026-10-06 |
| D4 | The download is synchronous. | No saved list has more than 1,000 items today. See Alternatives. | Design |

```mermaid
sequenceDiagram
  participant W as Saved list page
  participant C as SavedListController
  participant P as PriceService
  participant E as ERP
  W->>C: GET /lists/{id}/export
  C->>C: access, flag, size limit
  C->>P: resolveBatch(customerId, itemIds)
  P->>E: up to 20 calls at the same time (cache misses only)
  P->>C: prices
  C->>W: CSV stream, audit event
```

### Interfaces
`GET /api/v1/lists/{listId}/export?format=csv`

| Status | Condition and body |
|---|---|
| 200 | CSV in the format below. Headers: `Content-Type: text/csv`, `Content-Disposition: attachment; filename="<list-name>-<YYYY-MM-DD>.csv"` |
| 403 | The user does not have read access. |
| 404 | The flag is off for the tenant, or the list does not exist. |
| 413 | The list has more items than `lists.export.maxItems`. `{"error": "LIST_TOO_LARGE", "maxItems": 1000, "itemCount": 1204}` |

CSV format: one header row, then one row for each item, with these columns in this order: `part_number`, `description`, `brand`, `uom`, `quantity`, `unit_price`, `extended_price`.

Config key: `lists.export.maxItems`, default `1000`. [ASSUMPTION] The default is enough. The largest saved list today has 640 items.

Audit event `LIST_EXPORTED`: `{ userId, listId, itemCount }`.

New method:

```java
Map<String, Optional<Price>> PriceService.resolveBatch(String customerId, List<String> itemIds)
```

storefront-web reads `lists.csvExport` from the existing tenant feature-flag payload. [ASSUMPTION] This payload already sends tenant flags to the frontend.

### UI text
| Where | Text |
|---|---|
| Export button | Export CSV |
| Failure, 413 | This list has more than 1,000 items. Remove items to export it. |
| Failure, other | The export did not complete. Try again. |

### Alternatives Considered
**Asynchronous export with email delivery.** This option supports lists of any size. But it needs a job queue and a new email template. If the logs show 413 responses, examine this option again.

## Acceptance Criteria
- **AC-1** (FR-1, FR-2)
  - Given: the flag is on and the owner has a list with 3 items.
  - When: the owner exports the list.
  - Then: the CSV has the header and 3 rows in the Interfaces column order. Each `unit_price` is the price that the storefront shows. The audit log has one `LIST_EXPORTED` event with the owner ID, the list ID, and `itemCount` 3.
- **AC-2** (FR-1) For each case, the export request gets this answer.

  | # | Given | Then |
  |---|---|---|
  | 1 | The owner shares the list with user B as read-only. B exports it. | 200 with the CSV |
  | 2 | User C has no access to the list. | 403 |
  | 3 | No list has the ID 99999. | 404 |
  | 4 | The flag is off for the tenant. | 404 |
  | 5 | The list has 1,001 items and the default limit applies. | 413 with `itemCount: 1001` |

- **AC-3** (FR-2) Given the ERP times out for 1 of 10 items, when the user exports the list, then the CSV has all 10 rows. Only the price cells of that row are empty.
- **AC-4** (FR-3) For each case, the saved list page behaves as shown.

  | # | Given | Then |
  |---|---|---|
  | 1 | The flag is on. The owner clicks Export CSV. | The browser downloads `<list-name>-<YYYY-MM-DD>.csv`. |
  | 2 | The flag is off. The owner opens the page. | The page does not show the button. |
  | 3 | The list has 1,001 items. The owner clicks Export CSV. | The page shows the 413 text from UI text. |

- **AC-5** (NFR-1)
  - Given: a list with 500 items, a cold cache, and an ERP stub with 200 ms latency.
  - When: the user exports the list.
  - Then: the export completes in less than 10 seconds.

## Test Plan
Integration tests in `SavedListExportIT.java` cover AC-1 to AC-3. These tests use a WireMock stub for the ERP. A test in the existing Gatling suite covers AC-5. Playwright tests cover AC-4.

## Rollout and Rollback
The feature flag `lists.csvExport` controls the feature. Its default value is off.

1. Deploy storefront-api.
2. Deploy storefront-web.
3. Enable the flag for the pilot tenants.
4. If `list_export_price_failures` is more than 5% of `list_export_rows` for one day, disable the flag.

To roll back, disable the flag. The feature writes no data, so no cleanup is necessary.

## Observability
- `list_export_duration_ms`: histogram, with a tag for the item-count range.
- `list_export_rows`: counter of exported rows.
- `list_export_price_failures`: counter of rows with empty price cells.

## Risks
- **Load on the ERP.** Exports of large lists with a cold cache send many calls to the ERP. Mitigation: D2. [OPEN] See OQ-2.

## Open Questions
- **OQ-1** Is 1,000 items the correct default for `lists.export.maxItems`? Suggested owner: s.patil (product). Blocks: nothing, because the value can change after launch.
- **OQ-2** Does the ERP rate limit apply to each tenant or to all tenants together? Is 20 parallel calls for each export in that limit? Suggested owner: k.menon. Blocks: rollout after the pilot tenants.
- **OQ-3** Does the tenant feature-flag payload already send flags to storefront-web? Suggested owner: k.menon. Blocks: Slice 3.

## Implementation Plan

### Slice 1: Batch pricing
- **Delivers:** Prerequisite for FR-2 and NFR-1
- **Verified by:** Unit tests for `resolveBatch` in `PriceServiceTest.java`: full cache, empty cache, and ERP timeout
- **Depends on:** none
- **Changes:**
  - `PriceService` (modified): add `resolveBatch`. See Interfaces.
- **Interface impact:** New public method. See Interfaces.
- **Done when:** The unit tests pass. No code calls the method yet.
- **Constraints:** Do not change the behavior of `PriceService.resolve`.

### Slice 2: Export endpoint
- **Delivers:** FR-1, FR-2, NFR-1
- **Verified by:** AC-1 to AC-3 in `SavedListExportIT.java`, AC-5 in the Gatling suite
- **Depends on:** Slice 1
- **Changes:**
  - `SavedListController` (modified): add the export endpoint. See Interfaces.
  - CSV writer for saved lists (new): write rows in the format in Interfaces.
  - `FeatureFlags` and export config (modified): add `lists.csvExport` (default off) and `lists.export.maxItems` (default 1000).
- **Interface impact:** New endpoint, config key, and audit event. See Interfaces.
- **Done when:** AC-1 to AC-3 and AC-5 pass. The metrics in Observability are emitted. The existing `SavedListControllerTest` passes.
- **Constraints:** Do not change the existing `getList` endpoint.

### Slice 3: Export button
- **Delivers:** FR-3
- **Verified by:** AC-4 in Playwright tests
- **Depends on:** Slice 2, OQ-3
- **Changes:**
  - Saved list page in storefront-web (modified): add the Export CSV button and the failure text.
- **Interface impact:** none
- **Done when:** AC-4 passes.
- **Constraints:** none
