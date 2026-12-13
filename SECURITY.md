# Security policy

## Supported versions

Fixes go into the latest `0.1.x` release. The project is before 1.0 and things may change.

## Reporting a vulnerability

Please do not put the details of a security problem in a public issue. If the repository's
**Security** tab offers "Report a vulnerability", use it. If it does not, open an issue that says only
that you have a security matter to discuss, and a private channel will be arranged.

Include the affected version or commit, steps to reproduce and the impact.

## What matters here

- Personal data: the census file in `data/raw/` contains contact details published by FMCSA. Report
  any place where they are copied elsewhere in the project.
- Loading downloaded archives and model files. LimiX checkpoints are not bundled; check the SHA-256
  in the [LimiX guide](docs/limix.md) before using one.
- Credentials or tokens appearing in the repository.
