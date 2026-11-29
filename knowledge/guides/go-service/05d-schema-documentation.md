---
title: Schema comments and example data
description: Engine-specific SQL examples for documenting tables, columns, indexes and JSON fields.
group: data
capabilities: data, schema-documentation
---
# 5d. Schema Comments and Example Data

This on-demand example implements [DB-23](../../standards/database/STANDARD.md). Schema design and naming remain in [chapter 5c](05c-schema-design.md). Examples are synthetic, not a required application schema. Never include credentials, real customer records, or production identifiers.

## SQLite annotated schema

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

## Engine-native comment syntax

- **PostgreSQL:** use `COMMENT ON TABLE agents IS 'Agent profiles; example username=emma';`, `COMMENT ON COLUMN agents.preferences IS 'Preferences; example {"theme":"dark","digest":true}';`, and `COMMENT ON INDEX idx_issues_assignee_id_status IS 'Assignee/status lookup; example assignee_id=1 AND status=TODO';`.
- **MySQL:** use `COMMENT '...'` on table and column definitions and index definitions (including `CREATE INDEX ... COMMENT '...'`). Respect engine comment length limits.
- **SQLite:** use descriptive `--` comments in versioned SQL migrations or a maintained schema catalog; SQL comments are not separately queryable object metadata.


## Review checklist

- Each new or changed table has a purpose and one synthetic example record.
- Each new or changed column has a meaning, sample value and relevant unit or null semantics.
- Each explicit index has the query or constraint it serves and a representative predicate.
- Each JSON column includes valid JSON with key meanings, not merely `{...}`.
- Use native database comments when supported, otherwise document them next to SQL migrations or in a versioned schema reference. Verify comments remain available to maintainers.

Sources: [PostgreSQL COMMENT](https://www.postgresql.org/docs/current/sql-comment.html), [MySQL CREATE TABLE](https://dev.mysql.com/doc/refman/8.4/en/create-table.html), [MySQL CREATE INDEX](https://dev.mysql.com/doc/refman/8.4/en/create-index.html), [SQLite CREATE TABLE](https://sqlite.org/lang_createtable.html).
