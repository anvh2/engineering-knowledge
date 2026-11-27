# 1. Layout and dependencies

## Repository layout (Keep)
```
cmd/                 CLI: main, one command per process role (server, consumers, jobs)
config/              Config structs, defaults, Validate()
db/migrations/       Numbered SQL migrations (see chapter 5)
db/scripts/          One-off SQL for backfills, reviewed like migrations
docs/                ARCHITECTURE.md and design notes
internal/
  handler/<audience>/  gRPC handlers grouped by audience: app, cp (back office), internal, report, event
  service/<domain>/    Business logic, one package per domain
  model/               Persisted types, status enums, transition tables, generated query filters
  store/               Repositories, custom queries, transactions
  external/            Clients for other services, one file per dependency
  consumer/ kafka/     Message intake: decoding and ack; calls handlers or services
  job/                 Batch jobs and backfills
  pkg/                 Small internal helpers (converters, crypto, rbac); no domain logic
pkg/                 Helpers that are genuinely reusable outside this service
test/                Integration tests behind //go:build integration, golden fixtures
```
One binary serves every role. Each process role is a CLI command (`server`, `consumer`, `job-x`), and every role shares the same wiring code.

## Where does my code go? (Keep)
| You are adding | Put it in | Not in |
| --- | --- | --- |
| A new RPC | `internal/handler/<audience>/<rpc_name>.go` | an existing file with other RPCs |
| A business rule or calculation | `internal/service/<domain>/` | the handler |
| A query that the generated filters cannot express | `internal/store/<table>.go`, with an explicit column list | the service, via raw `DB()` |
| A status or transition | `internal/model/<entity>.go` | string literals in services |
| A call to another service | `internal/external/<service>.go` behind a small interface | directly in a service with a gRPC stub |
| A third-party wire protocol (signing, parsing) | `external/<provider>/` (a protocol client) | the adapter |
| The mapping from that protocol to our contract | `internal/service/<capability>/<provider>/` (an adapter) | the protocol client |
| Per-programme or per-tenant rules | a resolver or policy package (`internal/program/`) | `if code == "X"` scattered across services |
| A data fix over existing rows | `internal/job/` plus a CLI command with `--dry-run` | a migration |

## Dependency direction (Keep, enforce)
```
cmd -> handler -> service -> store -> model
                   |  -> external
consumer/job -> handler(event) or service
```
- Models import no layer above them. A model that imports `config` is a smell (**Avoid**): pass the needed value as a parameter.
- Domain modules form a one-way chain. A module may import earlier modules, never later ones. The reviewed content service uses Learning -> Practice -> Progress -> Outcome.
- A documented chain must be checked by a test (**Adopt**, ARC-05). An unchecked chain was already broken once. Example check:

```go
// internal/service/deps_test.go
func TestModuleChain(t *testing.T) {
    tier := map[string]int{"catalog": 0, "attempt": 1, "progress": 2, "outcome": 3}
    pkgs, err := packages.Load(&packages.Config{Mode: packages.NeedName | packages.NeedImports}, "./...")
    if err != nil {
        t.Fatal(err)
    }
    for _, p := range pkgs {
        from, ok := tier[moduleOf(p.PkgPath)]
        if !ok {
            continue
        }
        for imp := range p.Imports {
            if to, ok := tier[moduleOf(imp)]; ok && to > from {
                t.Errorf("%s imports later module %s", p.PkgPath, imp)
            }
        }
    }
}
```
An alternative with no new dependency: run `go list -f '{{.ImportPath}} {{join .Imports " "}}' ./internal/service/...` in CI and check the output with a short script.

## Naming (Keep)
- Packages: short lowercase domain nouns (`attempt`, `scoring`, `settlement`). When a package name is misleading, rename it rather than documenting the confusion.
- Files: one concept per file. Handler files are named after the RPC in snake case (`get_unit_progress.go`).
- Generated files carry a `generated` or `.gen.go` suffix and are never edited by hand. Regenerate with `go generate ./...`.
- Mocks are generated only when a test uses them (chapter 9). Delete unused generated mocks.
- Never put `_test` inside the name of a non-test file. A file such as `placement_test_unlock.go`, about a "placement test" feature, is easily mistaken for a test file: `grep -v _test`, glob patterns and reviewers all misread it. Prefer `placementtest_unlock.go` or `ladder_unlock.go`.

## One implementation per behaviour (Adopt, ARC-10)
Delete dead code instead of keeping it "just in case". A second importer for an old file format, with no production caller, was still edited alongside the live importer in every one of its last six commits. Each fix was paid for twice, and its tests mostly skip. When two formats really are needed, share the row model and the persistence code, and keep only the parsing separate.

## Checklist
- [ ] New code sits in the layer the table names.
- [ ] No import from a later module, and the chain test passes.
- [ ] No new file above about 1000 lines without a reason (GO-14).
