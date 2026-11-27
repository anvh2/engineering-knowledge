# 5. Persistence

## Models (Keep)
```go
type EnrollmentStatus string

const (
    EnrollmentPending  EnrollmentStatus = "PENDING"
    EnrollmentActive   EnrollmentStatus = "ACTIVE"
    EnrollmentEnded    EnrollmentStatus = "ENDED"
    EnrollmentCanceled EnrollmentStatus = "CANCELED"
)

//go:generate <querybuilder> -in $GOFILE -out querybuilder_generated_<file>.go
type Enrollment struct {
    ID         uint64           `gorm:"column:id;primaryKey;autoIncrement:false" json:"id"`
    ProfileID  uint64           `gorm:"column:profile_id" json:"profile_id"`
    CourseCode string           `gorm:"column:course_code" json:"course_code"`
    Status     EnrollmentStatus `gorm:"column:status" json:"status"`
    Meta       EnrollmentMeta   `gorm:"column:meta;serializer:json;type:json" json:"meta"`
    CreatedAt  time.Time        `gorm:"column:created_at" json:"created_at"`
    UpdatedAt  time.Time        `gorm:"column:updated_at" json:"updated_at"`
}
```
- Statuses are typed string constants in upper snake case, stored as `VARCHAR`.
- Money is `int64` minor units plus a currency column (DB-08). Timestamps are stored in UTC (`DATETIME(3)`, connection `loc=UTC`).
- IDs: snowflake IDs generated in the service are exposed to clients as opaque decimal strings, never as JSON numbers, which JavaScript clients cannot hold exactly.
- JSON columns use typed structs with a serializer, never `map[string]any`, except for audit payloads.
- Generated filters and updaters (`NewXFilters().FieldEq(v)`, `NewXUpdater().SetField(v)`) are the default query API. Never edit generated files.
- Nil-safe getters (`func (e *Enrollment) GetStatus()`) let callers chain on optional rows.

## State machines (Adopt, ARC-07, DB-03)
Declare the transitions **and enforce them on every write**:
```go
var enrollmentTransitions = map[EnrollmentStatus][]EnrollmentStatus{
    EnrollmentPending:  {EnrollmentActive, EnrollmentCanceled},
    EnrollmentActive:   {EnrollmentEnded, EnrollmentCanceled},
}

func (e *Enrollment) Transit(to EnrollmentStatus) error {
    if !slices.Contains(enrollmentTransitions[e.Status], to) {
        return fmt.Errorf("enrollment %d: %s -> %s not allowed", e.ID, e.Status, to)
    }
    e.Status = to
    return nil
}
```
**Avoid** a transition table that no code reads. One service declares the attempt-status table, but updates set the status directly through the updater, so nothing stops an invalid move. The payment service shows the target pattern: lock, `Transit`, write state, write event, in one transaction.

When a transition depends on the current row, either lock the row first or use a conditional update (`UPDATE ... SET status = ? WHERE id = ? AND status IN (?)`) and treat zero affected rows as a lost race.

## The store (Keep)
- `store.Store` composes small interfaces: per-table repositories (`Enrollments()` returning the generic repository), custom query methods, and `WithTransaction`.
- Custom queries live in `store/<table>.go`, take `ctx` first, and **select an explicit column list** shared as a package variable, so new columns are not read by accident.
- Return `(*T, bool, error)` or a typed `ErrNotFound` sentinel for single-row reads. Pick one per repository and keep it.
- Bound every list query: pass a limit, or page by key. `FindAll` with only filters is acceptable only on small reference tables.
- Name fields after what they hold. **Avoid** a field named `activityRewardClaim` that holds the activity-progress repository.

## Unique keys as the backstop (Keep)
Read-then-create code ("unlock the test if no progress row exists") races when two events arrive together. A unique key on the natural identity (`profile_id, profile_type, activity_id`) turns the race into a duplicate-key error. The event is redelivered, the second run sees the row, and both converge. Every read-then-create needs such a key.

Soft delete conflicts with unique keys: a soft-deleted row still occupies the key, so the entity cannot be created again. Choose per table, and write the choice in the migration:
- hard delete;
- a unique key that includes a deletion marker (for example a generated column that is NULL while the row is live);
- restore instead of recreate.

## Transactions (Keep, with a fix)
```go
err := s.store.WithTransaction(ctx, func(tx store.Store) error {
    e, err := tx.LockEnrollment(ctx, id) // SELECT ... FOR UPDATE: parent first, then children by id
    if err != nil {
        return err
    }
    if err := e.Transit(model.EnrollmentEnded); err != nil {
        return err
    }
    if err := tx.UpdateEnrollment(ctx, e); err != nil {
        return err
    }
    return tx.AppendEvents(ctx, event.EnrollmentEnded(e))
})
```
- Use only `tx` inside the callback. Using `s.store` inside it writes outside the transaction.
- The transactional store must carry every dependency of the normal store. **Avoid** building it with a constructor that drops clients set later (for example a `WithXClient` setter that the transaction copy does not receive): such code panics on nil only inside transactions.
- Wrap the transaction error once. `WithTransaction` should not add a prefix that callers add again.
- Keep slow work (provider calls, uploads) outside the transaction. Commit a claim or a draft, call out, then reopen a transaction to record the outcome (chapters 7 and 11).
- Methods that take part in a caller's transaction take the store as a parameter (`End(ctx, st, ...)`). They never open their own transaction on `s.store`, which would create a second, independent transaction (chapter 11).

## Processing records (Adopt)
Rows that track long work (imports, exports, generation jobs) move NEW or READY -> PROCESSING -> SUCCESS or FAILED:
- Every exit path sets a terminal status, including early "rejected" exits. **Avoid** today's import path that records an error message but leaves the status at PROCESSING.
- PROCESSING carries `started_at` (or a heartbeat). A reaper job returns rows stuck longer than the maximum run time to READY or FAILED. Otherwise a crash leaves the row stuck forever, because redelivery skips anything that is not READY.
- "Replace" operations validate the new input completely first, then delete and insert in **one** transaction per unit of replacement. **Avoid** soft-deleting the old rows before validation: a failed validation then leaves the unit empty.
- Per-sheet or per-batch transactions are acceptable only if the status reports partial success and a rerun is idempotent.

## Locks (Keep, DB-03, DB-04, DB-09)
- Lock order: parent row, then child rows sorted by ID. Every writer of the aggregate uses the same order.
- Queue claims: `SELECT id ... ORDER BY due_at LIMIT ? FOR UPDATE SKIP LOCKED`, then set `due_at = now + lease` in the same short transaction.
- Redis locks (`cache.Obtain`) reduce contention. They do not make a write correct on their own; see chapter 8.

## Migrations (Keep; D-04 for down files)
- Numbered files: `000020_add_enrollment_source.up.sql` plus `.down.sql` where the team uses down files. A single forward-only file is acceptable only before the first production deploy.
- **Keep**: column `COMMENT`s that state meaning, units and which job backfills them.
- **Adopt**: expand, backfill, contract.
  1. A migration adds a nullable or defaulted column.
  2. A job with `--dry-run` fills it (chapter 7).
  3. Code switches to reading the column.
  4. A later migration adds constraints or drops the old column.
  
  Say in the merge request which step this is.
- Be consistent about schema qualification: either every statement names the schema or none does. **Avoid** an up file that qualifies the table while its down file does not.
- **Avoid** `AutoMigrate` against shared databases, including from tests (DB-06). Tests apply the migration files.
- Constants that bound input (`MaxRefLength`) match the column sizes in the migration; reference the migration in the comment.

## Checklist
- [ ] Every status change goes through `Transit` or a conditional update.
- [ ] Every write path names its transaction boundary and lock order.
- [ ] New list queries are bounded; new custom queries list their columns.
- [ ] Migration has comments, a rollout step, and matching constants.
