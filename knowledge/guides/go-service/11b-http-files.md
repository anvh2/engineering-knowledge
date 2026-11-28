---
title: HTTP clients and file handling
description: Outbound HTTP client rules, bounded downloads, safe archive extraction and the temporary file lifecycle.
group: integration
capabilities: api, external-integration
---
# 11b. HTTP Clients and File Handling

## HTTP Clients (SEC-09, GO-15)

- Initialize reusable HTTP clients through dependency wiring and inject them into external adapters; reuse clients and connection pools.
- Configure request, connection, TLS handshake, and response header timeouts.
- Centralize common tracing, metrics, and retry policies in shared transports or client middleware.
- Never use `http.DefaultClient`, `http.Get`, or `http.Post` for production outbound calls; build requests with `http.NewRequestWithContext`.
- Validate status codes before processing bodies; always close bodies and handle read and close errors.
- Bound response body sizes before reading or decoding; never read unbounded bodies into memory.
- Enable TLS certificate verification (SEC-06).
- Validate outbound destinations against configured trust boundaries; prevent SSRF when destinations are influenced by user input; enforce restrictions at connection time to prevent DNS rebinding and apply them to redirects.
- Never forward credentials to untrusted destinations; never log authorization headers, credentials, or sensitive payloads.
- Apply the retry and idempotency rules in chapter 11; never expose upstream response bodies to clients (ARC-09).

## Downloads

```go
func (c *Client) Download(ctx context.Context, url string, maxBytes int64, dst io.Writer) error {
    logger := log.WithTracingContextValues(c.log, ctx).WithName("Client.Download")

    if maxBytes <= 0 {
        return ErrInvalidDownloadLimit
    }

    req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
    if err != nil {
        return err
    }

    resp, err := c.httpClient.Do(req)
    if err != nil {
        return err
    }
    defer func() {
        if err := resp.Body.Close(); err != nil {
            logger.Error(err, "response body close failed")
        }
    }()

    if resp.StatusCode != http.StatusOK {
        return fmt.Errorf("%w: status %d", ErrUnexpectedHTTPStatus, resp.StatusCode)
    }
    if resp.ContentLength > maxBytes {
        return ErrDownloadTooLarge
    }

    n, err := io.Copy(dst, io.LimitReader(resp.Body, maxBytes))
    if err != nil {
        return err
    }
    if n == maxBytes {
        extra, err := io.Copy(io.Discard, io.LimitReader(resp.Body, 1))
        if err != nil {
            return err
        }
        if extra > 0 {
            return ErrDownloadTooLarge
        }
    }
    return nil
}
```

- Define reusable download errors in the owning package; the calling service logs a failed download once (GO-11).
- Configure download timeouts and maximum sizes; validate URLs through the client's security policy.
- Stream downloads instead of buffering whole files; use `Content-Length` only for early rejection and enforce actual byte limits while streaming.
- Download into temporary files, remove partial files on failure, and move files to their destination only after validation.
- Validate expected file types and checksums when available; never trust extensions or content types alone.

## Archive Extraction

- Treat every archive as untrusted, including archives from internal storage; extract into a dedicated temporary directory.
- Reject absolute paths, paths that escape the extraction directory (zip-slip), symbolic and hard links, unsupported file types, and duplicate destination paths.
- Configure maximum archive size, entry count, per-entry size, and total extracted size; enforce them on actual copied bytes, never on header declarations alone.
- Reject nested archives unless explicitly supported with bounded recursion.
- Use fixed permissions (`0o644` files, `0o755` directories, stricter for sensitive files); never preserve executable bits or ownership from archives.
- Close readers and file handles promptly; stop when the context is canceled.
- Validate extracted content before importing or publishing it; remove incomplete output on failure.

## Temporary File Lifecycle

- Create temporary files and directories with `os.CreateTemp` and `os.MkdirTemp`; assign explicit ownership.
- Register cleanup immediately after creation, for the original temporary directory, not only child paths.
- Handle cleanup errors per chapter 6; never accumulate temporary files across runs or remove paths outside the operation's directory.

```go
dir, err := os.MkdirTemp("", "import_*")
if err != nil {
    return err
}
defer func() {
    if err := os.RemoveAll(dir); err != nil {
        logger.Error(err, "temporary directory cleanup failed")
    }
}()

return s.ImportArchive(ctx, archive, dir)
```
