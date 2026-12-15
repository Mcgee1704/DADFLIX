# Security policy

## Versions

Report problems against the latest [public release](https://github.com/Mcgee1704/DADFLIX/releases/latest) or `main`. If a problem only occurs in an older version, include the tag and say whether you have tested the current release. This is a community project without a guaranteed response time or a maintenance schedule for old releases.

## Report privately

Use [GitHub private vulnerability reporting](https://github.com/Mcgee1704/DADFLIX/security/advisories/new). Include the affected component, release or commit, operating system, expected behavior, observed result and a minimal example made with synthetic media. Describe the impact on the household, such as unexpected access to another person's files.

Never attach personal clips, real catalogs, recordings of the household, account credentials, PINs, keys or unredacted logs. Keep sensitive details out of public issues and pull requests. Use the private report to discuss reproduction, a fix and disclosure.

## Deployment boundaries

The web demo runs on loopback and has no authentication. The access policy is a separately tested model. A signed USB catalog does not encrypt media. Use a fresh export with only titles everyone holding the drive may see. See [Privacy](docs/Privacy.md) for the trust boundaries of the public player.
