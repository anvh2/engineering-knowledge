---
title: Modular monolith testing
description: Unit test pairing and cross-module acceptance tests with release isolation.
group: architecture
capabilities: architecture, go-monolith
---
# Modular monolith testing

Apply TST-15: one corresponding unit test file beside each production file requiring tests. Extend existing files; no empty declaration tests. Consolidate helpers and preserve assertions. Classify tests by the behavior and boundaries exercised, not merely by whether a database is embedded; D-43 remains open. Put cross-component integration, smoke, E2E and acceptance tests under tests/; shared fixtures and mocks under tests/fixtures/ and tests/mocks/ where appropriate. Use build tags for real infrastructure (TST-06). Prefer configured mock generators (TST-08); behavioral simulators may be handwritten when interface mocks cannot represent the protocol. Do not export methods solely for tests. Exclude test-only implementations and assets from release dependency graphs. Put layout validators under tools/. Run build, vet, race and applicable integration checks; report actual results (TST-04, TST-11).

Example: service.go pairs with service_test.go; extend it for regressions rather than service_extra_test.go or service_v2_test.go. Do not create artificial production files to justify extra test files. Apply TST-17 to release builds.
