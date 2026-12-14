# Security policy

## Supported versions

We correct problems only in the latest release. The project is before version 1.0, and it can change.

## How to report a problem

Do not put the details of a security problem in a public issue.

1. Open the **Security** tab of the repository.
2. If it shows "Report a vulnerability", use it.
3. If it does not, open an issue that says only that you have a security matter. We will then arrange
   a private channel.

Include this information:

- the version or commit
- the steps to cause the problem
- the effect.

## Important areas

- **Personal data.** The census files in `data/raw/` contain contact details that FMCSA published.
  Report each other location in the project that has a copy of them.
- **Downloaded files.** The code loads archives and model files. The repository does not include LimiX
  checkpoints. Before you use one, check its SHA-256 against the [LimiX guide](docs/limix.md).
- **Credentials.** Report each password or token that you find in the repository.
