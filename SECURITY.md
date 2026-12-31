# Security Policy / Política de Segurança

> [!WARNING]
> **Pre-alpha notice:** Auro-Blood is early pre-alpha and builds on Blood `0.0.x`, whose ownership checker has known gaps and whose built-in cryptography/TLS packages are unaudited. Do not deploy pre-alpha builds in security-critical production environments.

## Reporting a Vulnerability (EN)

**Please do not report security vulnerabilities through public GitHub issues.**

Report vulnerabilities privately using [GitHub Security Advisories](https://github.com/pdl-clay/auro-blood/security/advisories/new). Include:

- Affected package (`auro-core`, `auro-hot`, `auro-cli`, etc.) and commit/version.
- Blood toolchain version (`blood --version`) and OS/architecture.
- Minimal reproduction steps and expected impact.

If the vulnerability originates in the Blood compiler, standard library, or `pkg/ui`, please report it directly to [`anomalyco/blood` Security Advisories](https://github.com/anomalyco/blood/security/advisories/new).

## Reportando uma Vulnerabilidade (PT-BR)

**Por favor, nunca reporte vulnerabilidades de segurança em issues públicas.**

Envie relatos privados via [GitHub Security Advisories](https://github.com/pdl-clay/auro-blood/security/advisories/new), informando o pacote afetado, a versão da toolchain Blood (`blood --version`), o sistema operacional e um exemplo mínimo de reprodução.

Falhas originadas no compilador Blood, na `std` ou no `pkg/ui` devem ser reportadas diretamente em [`anomalyco/blood`](https://github.com/anomalyco/blood/security/advisories/new).

## Supported Versions / Versões Suportadas

| Version / Versão | Supported / Suporte |
|---|---|
| `main` (pre-alpha) | Best effort / Melhor esforço |
| `< 0.1.0` | No backports / Sem backports |
