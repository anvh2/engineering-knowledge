---
title: Schema comments and example data
description: Engine-specific SQL examples for documenting tables, columns, indexes and JSON fields.
group: data
capabilities: data, schema-documentation
---
# Schema Comments and Example Data

Examples for [DB-23](../../standards/database/STANDARD.md); schema design is in [Schema Design](schema-design.md).

## SQLite annotated schema

Illustrative SQLite DDL:

```sql
-- Persistent agent profiles.
-- Example: {"id":1,"username":"emma","display_name":"Emma",
-- "uid":7290000012345,"preferences":{"theme":"dark","digest":true}}
CREATE TABLE agents (
    id INTEGER PRIMARY KEY AUTOINCREMENT, -- Internal key; example 1.
    username TEXT NOT NULL, -- Unique mention name; example 'emma'.
    display_name TEXT NOT NULL, -- UI label; example 'Emma'.
    uid INTEGER NOT NULL, -- Public Snowflake ID; example 7290000012345.
    -- UI preferences; example {"theme":"dark","digest":true}.
    -- theme: color preference; digest: enable summary notifications.
    preferences TEXT NOT NULL DEFAULT '{}',
    CONSTRAINT uq_agents_username UNIQUE (username),
    CONSTRAINT uq_agents_uid UNIQUE (uid)
);

-- Tracked work and lifecycle.
-- Example: {"id":10,"assignee_id":1,"status":"TODO","revision":1,
-- "created_at":"2026-11-29T08:00:00Z","updated_at":"2026-11-29T08:05:00Z"}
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

Unique constraints create implicit indexes; do not add redundant indexes (DB-17).

## Engine-native comment syntax

- **PostgreSQL:** use `COMMENT ON TABLE agents IS 'Agent profiles; example id=1, username=emma, display_name=Emma, uid=7290000012345, preferences={"theme":"dark","digest":true}';`, `COMMENT ON COLUMN agents.preferences IS 'Preferences; example {"theme":"dark","digest":true}; theme: color preference; digest: enable summary notifications';`, and `COMMENT ON INDEX idx_issues_assignee_id_status IS 'Assignee/status lookup; example assignee_id=1 AND status=TODO';`.
- **MySQL:** use `COMMENT '...'` on table and column definitions and index definitions (including `CREATE INDEX ... COMMENT '...'`). Respect engine comment length limits.
- **SQLite:** use descriptive `--` comments in versioned SQL migrations or a maintained schema catalog; SQL comments are not separately queryable object metadata.


Sources: [PostgreSQL COMMENT](https://www.postgresql.org/docs/current/sql-comment.html), [MySQL CREATE TABLE](https://dev.mysql.com/doc/refman/8.4/en/create-table.html), [MySQL CREATE INDEX](https://dev.mysql.com/doc/refman/8.4/en/create-index.html), [SQLite CREATE TABLE](https://sqlite.org/lang_createtable.html).
