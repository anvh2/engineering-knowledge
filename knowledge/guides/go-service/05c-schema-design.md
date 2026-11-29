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

Illustrative SQLite DDL, not a required application schema. Every table, column and explicit index is annotated with its purpose and synthetic examples (DB-23):

```sql
-- Table agents: persistent agent profiles; example username='emma'.
CREATE TABLE agents (
    id INTEGER PRIMARY KEY AUTOINCREMENT, -- Internal key; example 1.
    username TEXT NOT NULL, -- Unique mention name; example 'emma'.
    display_name TEXT NOT NULL, -- UI label; example 'Emma'.
    uid INTEGER NOT NULL, -- Public Snowflake ID; example 7290000012345.
    preferences TEXT NOT NULL DEFAULT '{}', -- JSON preferences; example {"theme":"dark","digest":true}.
    CONSTRAINT uq_agents_username UNIQUE (username),
    CONSTRAINT uq_agents_uid UNIQUE (uid)
);

-- Table issues: tracked work and its lifecycle; example status='TODO', assignee_id=1.
CREATE TABLE issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT, -- Internal issue key; example 10.
    assignee_id INTEGER, -- Optional assigned agent key; example 1 or NULL.
    status TEXT NOT NULL DEFAULT 'TODO', -- Lifecycle; example 'TODO'.
    revision INTEGER NOT NULL DEFAULT 1, -- Optimistic write version; example 1.
    created_at TEXT NOT NULL, -- UTC creation time; example '2026-11-29T08:00:00Z'.
    updated_at TEXT NOT NULL, -- UTC last modification; example '2026-11-29T08:05:00Z'.
    CONSTRAINT fk_issues_assignee_id FOREIGN KEY (assignee_id)
        REFERENCES agents(id) ON DELETE RESTRICT,
    CONSTRAINT chk_issues_status CHECK (status IN ('TODO', 'DONE')),
    CONSTRAINT chk_issues_revision CHECK (revision > 0)
);

-- Index: accelerates queries by assignee and status; example assignee_id=1 AND status='TODO'.
CREATE INDEX idx_issues_assignee_id_status
    ON issues (assignee_id, status);
```

SQLite preserves SQL comments in versioned migration files but has no native COMMENT ON metadata. The JSON example has `theme` (UI color preference) and `digest` (enable summary notifications); use valid JSON and document the expected key meanings. The unique constraints on `username` and `uid` create implicit indexes; document their uniqueness purpose in the table schema without adding redundant indexes.

The example uses auto-increment internal IDs; `agents.uid` illustrates a separate Snowflake public ID. Applications generate Snowflake values and must use a safe allocation policy; SQLite `INTEGER` represents a signed 64-bit integer. The composite index illustrates an assignee-filtered status query; validate against actual queries. A status constraint restricts values, not transitions. Enforce transitions and expected revision in the service transaction, and persist related activity in that transaction.

For systems with historical agent execution, use immutable snapshots for agent configuration; do not make historical runs depend on the current mutable profile. Store comments and activity as separate related records when they need independent ordering, querying or retention. Use auto-increment internal IDs by default. Snowflake suits high-write time-ordered records (orders, payments, messages, events); manage worker IDs and clock rollback. UUID v4 suits independent/offline generation and opaque public IDs; UUID v7 offers time ordering. Use `uid BIGINT` for Snowflake and `uid VARCHAR(64)` for UUID in engines that support those types; map to the engine's equivalent (for example `INTEGER` or `TEXT` in SQLite), enforce unique and non-null, and ensure the chosen type's value range is supported. Foreign keys use internal keys; public IDs are not authorization. Serialize 64-bit IDs as strings for JavaScript clients.

## Database comment representations

- **PostgreSQL:** use `COMMENT ON TABLE agents IS 'Agent profiles; example username=emma';`, `COMMENT ON COLUMN agents.preferences IS 'Preferences; example {"theme":"dark","digest":true}';`, and `COMMENT ON INDEX idx_issues_assignee_id_status IS 'Assignee/status lookup; example assignee_id=1 AND status=TODO';`.
- **MySQL:** use `COMMENT '...'` on table and column definitions and index definitions (including `CREATE INDEX ... COMMENT '...'`). Respect engine comment length limits.
- **SQLite:** use descriptive `--` comments in versioned SQL migrations or a maintained schema catalog; SQL comments are not separately queryable object metadata.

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

