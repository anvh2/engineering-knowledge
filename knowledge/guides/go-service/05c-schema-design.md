---
title: "Persistence: schema design and naming"
description: Relational schema naming, constraints, identifiers, indexes and database-specific adaptations.
group: data
capabilities: data
---
# 5c. Schema Design and Naming

Apply DB-12 through DB-18 in the database standard. These conventions are proposed until owner review. The project profile selects the engine and migration tool.

| Object | Convention | Example |
| --- | --- | --- |
| Table | plural snake_case | agents |
| Column | snake_case | display_name |
| Primary key | id | id |
| Foreign key | entity_id or role-qualified | assignee_id |
| Boolean | is_ or has_ | is_active |
| Timestamp | _at, UTC | created_at |
| Date | _date | start_date |
| Duration | explicit unit | duration_ms |
| Index | idx_table_columns | idx_issues_status |
| Unique | uq_table_columns | uq_agents_handle |
| Foreign key | fk_table_column | fk_issues_assignee_id |
| Check | chk_table_purpose | chk_issues_status |
| Junction | both entity names | project_repositories |
| Migration | version_action | 004_create_agents.sql |

## Design example

Illustrative SQLite DDL, not a required application schema:

```sql
CREATE TABLE agents (
    id TEXT NOT NULL PRIMARY KEY,
    handle TEXT NOT NULL,
    display_name TEXT NOT NULL,
    CONSTRAINT uq_agents_handle UNIQUE (handle)
);

CREATE TABLE issues (
    id TEXT NOT NULL PRIMARY KEY,
    assignee_id TEXT,
    status TEXT NOT NULL DEFAULT 'todo',
    revision INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    CONSTRAINT fk_issues_assignee_id FOREIGN KEY (assignee_id)
        REFERENCES agents(id) ON DELETE RESTRICT,
    CONSTRAINT chk_issues_status CHECK (status IN ('todo', 'done')),
    CONSTRAINT chk_issues_revision CHECK (revision > 0)
);

CREATE INDEX idx_issues_assignee_id_status
    ON issues (assignee_id, status);
```

The composite index illustrates an assignee-filtered status query; validate against actual queries. A status constraint restricts values, not transitions. Enforce transitions and expected revision in the service transaction, and persist related activity in that transaction.

Use immutable snapshots for historical agent configuration; do not make historical runs depend on the current mutable profile. Store comments and activity as separate related records when they need independent ordering, querying or retention. Choose identifier generation, deletion semantics, timestamp precision and audit fields explicitly.

## Engine adaptations

- PostgreSQL: native UUID, timestamptz and jsonb are available; row locks can use FOR UPDATE.
- MySQL: choose UUID representation, UTC timestamp handling and collation explicitly; verify constraint enforcement on the supported version.
- SQLite: enable foreign keys per connection; use explicit NOT NULL for text primary keys, UTC timestamp encoding, and short write transactions or conditional updates instead of FOR UPDATE. JSON validity checks depend on the supported engine build. SQLite serializes writers; WAL does not create concurrent writers.
- Do not duplicate indexes automatically created by primary or unique constraints. Constraint naming and identifier length limits differ by engine.

## Review checklist

- Identify aggregate owner, key strategy, relationships and deletion policy.
- Check nullability, defaults, allowed states, units and timestamp precision.
- Justify JSON versus relational columns and indexes against query patterns.
- Verify stale writes, retries and atomic history updates.
- Review migration compatibility and backfill; test empty database and supported upgrades.
