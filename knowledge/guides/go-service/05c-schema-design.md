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

## Design example

Illustrative SQLite DDL, not a required application schema:

```sql
CREATE TABLE agents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    display_name TEXT NOT NULL,
    uid INTEGER NOT NULL,
    CONSTRAINT uq_agents_username UNIQUE (username),
    CONSTRAINT uq_agents_uid UNIQUE (uid)
);

CREATE TABLE issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    assignee_id INTEGER,
    status TEXT NOT NULL DEFAULT 'TODO',
    revision INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    CONSTRAINT fk_issues_assignee_id FOREIGN KEY (assignee_id)
        REFERENCES agents(id) ON DELETE RESTRICT,
    CONSTRAINT chk_issues_status CHECK (status IN ('TODO', 'DONE')),
    CONSTRAINT chk_issues_revision CHECK (revision > 0)
);

CREATE INDEX idx_issues_assignee_id_status
    ON issues (assignee_id, status);
```

The example uses auto-increment internal IDs; `agents.uid` illustrates a separate Snowflake public ID. Applications generate Snowflake values and must use a safe allocation policy; SQLite `INTEGER` represents a signed 64-bit integer. The composite index illustrates an assignee-filtered status query; validate against actual queries. A status constraint restricts values, not transitions. Enforce transitions and expected revision in the service transaction, and persist related activity in that transaction.

For systems with historical agent execution, use immutable snapshots for agent configuration; do not make historical runs depend on the current mutable profile. Store comments and activity as separate related records when they need independent ordering, querying or retention. Use auto-increment internal IDs by default. Snowflake suits high-write time-ordered records (orders, payments, messages, events); manage worker IDs and clock rollback. UUID v4 suits independent/offline generation and opaque public IDs; UUID v7 offers time ordering. Use `uid BIGINT` for Snowflake and `uid VARCHAR(64)` for UUID in engines that support those types; map to the engine's equivalent (for example `INTEGER` or `TEXT` in SQLite), enforce unique and non-null, and ensure the chosen type's value range is supported. Foreign keys use internal keys; public IDs are not authorization. Serialize 64-bit IDs as strings for JavaScript clients.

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
- Confirm stored public IDs are unique and non-null, 64-bit IDs are safely encoded for JavaScript clients, and enum strings match API and database values.

