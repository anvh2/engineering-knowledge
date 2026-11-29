---
title: Persistence schema design and naming
description: Relational schema naming, constraints, identifiers, indexes and database-specific adaptations.
group: data
capabilities: data
---
# Schema Design and Naming

Follow [DB-12–DB-23](../../standards/database/STANDARD.md).

| Object | Convention | Example |
| --- | --- | --- |
| Table | plural snake_case | agents |
| Column | snake_case | display_name |
| Internal primary key | 64-bit integer | id |
| Public identifier | 64-bit integer (Snowflake) or native UUID / string | uid |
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

See [Schema Documentation](schema-documentation.md) for annotated SQL examples.

## Identifier and lifecycle guidance

Snowflake allocation must handle worker identity and clock rollback. UUID v4 supports independent generation; UUID v7 adds time ordering. Public IDs are not authorization (SEC-02). A status constraint restricts values, not transitions (ARC-07).

## Engine adaptations

Prefer native temporal and JSON types where supported; use consistent UTC timestamp precision.

| Type | PostgreSQL | MySQL | SQLite |
| --- | --- | --- | --- |
| UUID | UUID | VARCHAR(64) | TEXT |
| Timestamp | TIMESTAMPTZ | DATETIME(6), UTC | TEXT, ISO 8601 UTC |
| Date | DATE | DATE | TEXT, YYYY-MM-DD |
| JSON | JSONB | JSON | TEXT |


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
- Check schema documentation (DB-23).
- Confirm stored public IDs are unique and non-null, 64-bit IDs are safely encoded for JavaScript clients, and enum strings match API and database values.

