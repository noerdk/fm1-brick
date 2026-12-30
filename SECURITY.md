# Security

## Supported versions

Only the latest release gets fixes.

## What matters here

The port runs as root on a handheld, downloads firmware lists and packages over the network, and
parses files it did not write. The things worth reporting are:

- anything that lets a firmware list, a package or a file in `fm1/` run code or write outside
  `ports/fm1/`;
- the HUB tab accepting a package whose SHA-256 does not match the list;
- the port sending anything beyond what [docs/hub.md](docs/hub.md) says it sends.

## Reporting a vulnerability

Please do not open a public issue. Use GitHub's
[private vulnerability reporting](../../security/advisories/new) instead. You will get an answer
within a week, and credit in the fix's release notes if you want it.
