# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[semantic versioning](https://semver.org/) with `0.x` rules: a minor release may break, a patch
release may not.

## Unreleased

## 0.0.1 — 2026-12-09

- The package: `bonham_keel.product.Product` (the names a product passes in),
  `bonham_keel.logs` (JSON log lines, with the product's logger and fields),
  `bonham_keel.text.clean_text`, and `bonham_keel.records` (`LLMCallRecord` with the optional
  `reasoning` and `reasoning_chars`, left out of a dump when absent; `Usage`; `CheckStatus`,
  `DoctorCheck`, `DoctorReport`). Optional extras `store`, `worker`, `api`, `s3` and `testing`
  are declared for later releases. Ticket: CRL-3
- Releases: a `v<version>` tag builds the wheel and sdist and attaches them, `SHA256SUMS` and a
  build provenance attestation to the GitHub release. Ticket: CRL-3
