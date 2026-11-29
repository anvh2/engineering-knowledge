---
title: Persistence schema design and naming
description: Relational schema naming, constraints, identifiers, indexes and database-specific adaptations.
group: data
capabilities: data
---
# 5c. Schema Design and Naming

Apply DB-12–DB-22; the [database standard](../../standards/database/STANDARD.md) is authoritative. DB-12–DB-14 and DB-16–DB-18 are proposed; DB-15 and DB-19–DB-22 are owner-approved. These examples are illustrative and must not override existing project contracts (GEN-06).

| Object | Convention | Example |
| --- | --- | --- |
| Table | plural snake_case | agents |
| Column | snake_case | display_name |
| Internal primary key | 64-bit integer | id |
| Public identifier | BIGINT (Snowflake) or VARCHAR(64) (UUID) | uid |
| Enum value | UPPER_SNAKE_CASE | IN_PROGRESS |
| JSON column | business name | assigned |
| Foreign key column | entity_id or role-qualified | assignee_id |
| Lifecycle | explicit status | status |
| Boolean | genuinely binary attribute | allow_marketing_emails |
| Timestamp | _at, UTC | created_at |
| Date | _date | start_date |
| Duration | explicit unit | duration_ms |
| Index | idx_table_columns | idx_issues_status |
| Unique | uq_table_columns | uq_agents_username |
| Foreign key constraint | fk_table_column | fk_issues_assignee_id |
| Check | chk_table_purpose | chk_issues_status |
| Junction | both entity names | project_repositories |
| Migration | version_action | 004_create_agents.sql |

## Documentation example (DB-23)

For a fully annotated SQLite migration with comments on **each** table, column and index, a representative JSON object, and PostgreSQL/MySQL comment syntax, load [chapter 5d](05d-schema-documentation.md) on demand. Group and kind metadata never imply bulk loading.

## Identifier and lifecycle guidance

Use auto-increment internal IDs by default where the approved project rules apply. Snowflake suits high-write time-ordered records; UUID v4 suits independent/offline generation and opaque IDs, and UUID v7 offers ordering. Keep public `uid` unique and non-null, referencing internal keys in foreign keys. Serialize 64-bit IDs as strings to JavaScript clients. A status constraint restricts allowed values, not transitions; validate transitions and revisions in the same service transaction as the related activity. For historical agent runs, use immutable configuration snapshots rather than the current mutable profile.

## Engine adaptations

- PostgreSQL: timestamptz and jsonb are available; row locks can use FOR UPDATE.
- MySQL: use the selected UID representation, choose UTC timestamp handling and collation explicitly; verify constraint enforcement on the supported version.
- SQLite: enable foreign keys per connection; use explicit NOT NULL for text primary keys, UTC timestamp encoding, and short write transactions or conditional updates instead of FOR UPDATE. JSON validity checks depend on the supported engine build. SQLite serializes writers; WAL does not create concurrent writers.
- Do not duplicate indexes automatically created by primary or unique constraints. Constraint naming and identifier length limits differ by engine.

## Review checklist

- Identify aggregate owner, key strategy, relationships and deletion policy.
- Check nullability, defaults, allowed states, units and timestamp precision.
- Justify JSON versus relational columns and indexes against query patterns.
- Verify stale writes, retries and atomic history updates.
- Review migration compatibility and backfill; test empty database and supported upgrades.
- Confirm every new or changed table, column and explicit index has a purpose, synthetic example, and a valid JSON example where applicable (DB-23).
- Confirm stored public IDs are unique and non-null, 64-bit IDs are safely encoded for JavaScript clients, and enum strings match API and database values.

