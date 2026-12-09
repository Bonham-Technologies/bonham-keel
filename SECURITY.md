# Security Policy

## Supported Versions

bonham-keel is released as a wheel and sdist attached to
[GitHub Releases](https://github.com/Bonham-Technologies/bonham-keel/releases). Before `1.0.0`,
only the latest release and the default branch receive security fixes; a fix ships as the next
patch release, and the products that pin the package adopt it.

## Reporting a Vulnerability

Please **do not** open a public issue for security problems. Report privately via
[GitHub Security Advisories](https://github.com/Bonham-Technologies/bonham-keel/security/advisories/new).

Include reproduction steps and the version you tested (`python -c "import bonham_keel; print(bonham_keel.__version__)"`).
You should hear back within a few business days; please allow a reasonable window for a fix
before public disclosure.

## Scope notes

In scope: anything in this package that could expose a product's data to the wrong user, run
code from model output or a document, send data anywhere the product's configuration does not
name, or let a release asset differ from what its `SHA256SUMS` and attestation describe. A
vulnerability in a product's own code belongs to that product's repository.
