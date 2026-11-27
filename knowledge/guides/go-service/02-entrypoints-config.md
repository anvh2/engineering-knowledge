# 2. Entry points and configuration

## main and run (Adopt)
```go
func main() {
    if err := run(os.Args); err != nil {
        fmt.Fprintln(os.Stderr, "error:", err)
        os.Exit(1)
    }
}

func run(args []string) error {
    cfg, err := config.Load()
    if err != nil {
        return fmt.Errorf("load config: %w", err)
    }
    if err := cfg.Validate(); err != nil {
        return fmt.Errorf("invalid config: %w", err)
    }
    logger := cfg.Log.Build().WithName(cfg.ServiceName)
    app := newApp(cfg, logger) // commands close over cfg and logger
    return app.Run(args)       // pass args through, do not re-read os.Args
}
```
**Avoid**:
- Package-level `var cfg *Config` and `var logger` assigned inside `run`. Pass them to the command constructors instead (GO-12).
- `panic(err)` in `main`. Print the error and exit 1.
- `app.Run(os.Args)` when `run` received `args`.
- Ignoring errors from service registration, for example gateway handler registration that logs and returns nil. A route that fails to register must stop the process.

## Commands (Keep)
- One command per process role: `server`, each consumer, each job. Usage text says what the process does and which side effects it has.
- Job flags follow one shape (chapter 7): `--dry-run` (on by default for anything that writes), `--batch-size`, `--from-id` (exclusive), `--to-id` (inclusive), `--concurrency` (default 1).
- Flags are parsed into a `Params` struct in `cmd/` and passed to the job. The job does not read CLI context.

## Config struct (Keep)
- One `Config` struct, grouped by dependency (`MySQL`, `Redis`, `Kafka`, `Payment`, ...). Tags: `yaml`, `mapstructure`, and `json` where the struct is dumped.
- Defaults are set in `Load` before reading the file, so a missing key gets a working value. Document each field's unit and default in a comment:

```go
type SettleConfig struct {
    // Interval between passes. Default 1m.
    Interval time.Duration `yaml:"interval" mapstructure:"interval"`
    // Batch is the row limit per pass. Default 50.
    Batch int `yaml:"batch" mapstructure:"batch"`
}
```

## Validate before serving (Adopt)
Every service has a `Validate()` called at startup. It rejects:
- non-positive durations, sizes and limits;
- missing required URLs and identifiers;
- insecure flags outside local development (SEC-06):

```go
if c.Kafka.SkipTLSVerify && c.Env != EnvDev {
    return errors.New("kafka.skip_tls_verify is allowed only in dev")
}
```

## Secrets (Adopt, SEC-05)
- Tracked config files (`config_*.yaml` copied into images) contain only empty values or placeholders. Values come from environment variables or the secret store at deploy time, for example `MYSQL__PASSWORD`.
- Mark secret fields so they are never printed: `json:"-"`, or a `Secret` type whose `String()` and `MarshalJSON()` return `"***"`.
- **Avoid** logging the whole config at startup "outside prod". Staging logs are still logs. If you need a dump, provide a `config-dump` command that omits secrets.
- If a secret was ever committed, rotate it. Removing it in a later commit does not remove it from history.

## Database and client setup (Keep)
- Pool sizes come from config (`max_open_conns`, `max_idle_conns`, `conn_max_lifetime`), not literals (DB-07).
- Ping each dependency at startup and fail fast with a wrapped error that names the dependency (`redis ping: %w`).
- One client per downstream service, built once at startup and held in `internal/external.Service`. Timeouts and retries are set in that client's config, not per call.

## Checklist
- [ ] `run` returns errors; only `main` exits.
- [ ] New config fields have a default, a unit comment and a validation rule.
- [ ] No secret literal or insecure flag in any tracked config file.
