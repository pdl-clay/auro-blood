# AGENTS.md — Auro-Blood

Canonical instructions for AI coding agents and human contributors working in `pdl-clay/auro-blood`.

## Project Identity

- **What:** Native desktop application framework for the [Blood](https://blood-lang.org) programming language — Tauri's app shell over Blood's native GPU `pkg/ui`, with true view-level hot reload (`--export-rt` + `--emit dylib`).
- **Origin:** Brazilian open-source project (`pdl-clay`), sister project to [`pdl-clay/auro`](https://github.com/pdl-clay/auro) (Rust + GPUI).
- **License:** Dual-licensed `MIT OR Apache-2.0`.
- **Toolchain pin:** `workspace.blood` pins `toolchain: "0.0.28"`. Never bump the Blood toolchain inside unrelated PRs; upgrades happen in dedicated PRs using `blood rewrite --to X.Y.Z`.

## Architecture Map

| Path | Role | Capabilities (`caps`) |
|---|---|---|
| `workspace.blood` | Workspace root & compiler pin (`0.0.28`) | — |
| `packages/auro-core/` | Pure app contract: `AppConfig`, `LifecycleState`, versioned snapshot compatibility & restart labels | `[]` (pure) |
| `packages/auro-hot/` | Hot-reload runtime contracts: `GenerationTable`, `ReloadOutcome`, ABI-mismatch classification | `[]` (pure) |
| `packages/auro-cli/` | CLI entry (`auro_cli.main`): `doctor`, `version`, `help` (expanding to `new`, `dev`, `bundle`) | `[.Env, .Stdio]` |
| `docs/architecture/` | Design specs & invariants (`hot-reload.md`) | — |
| `docs/reference/` | Honest platform matrix (`platform-support.md`) | — |
| `llms.txt` | Compact navigation index for AI agents | — |

## Hard Engineering Invariants

1. **Never fork `pkg/ui` or `std`.** Keep the adapter boundary thin so `0.0.x` Blood upgrades stay cheap.
2. **Never `dlclose` old guest `.so`/`.dylib` generations during a dev session.** Unloading unmaps `.rodata` and invalidates static `str` slices stored in host-owned state. `auro_hot.GenerationTable` retains all loaded handles until host exit.
3. **Never silently ignore schema mismatches.** Guest dylibs must access host state via non-trapping `std.hot.try_with_box_mut`; `.None` classifies as `ReloadOutcome.SchemaMismatch` and triggers a labelled restart (`restarted (state restored|reset: <reason>)`).
4. **Keep `caps` minimal.** Core packages stay `caps: []`. Never grant `.Fs`, `.Net`, or `allow_ffi` where not strictly required.
5. **Blood `0.0.28` syntax traps to avoid:**
   - No inherent `impl Type { ... }` blocks; define methods as `pub fn Type.method(t: Type, ...)`.
   - `self` is not a keyword; name the receiver parameter explicitly (`mut t: GenerationTable`).
   - Leading-dot enum literals (`.Some(...)`, `.Dark`) require an expected type at the site (annotate `let x: Option<str> = ...` or pass inline).
   - Use `std.sys.Env.var("K")` and `std.os.args()` (excludes `argv[0]`).

## Mandatory Documentation & Changelog Rules

1. **Always update `CHANGELOG.md`.** Every PR or meaningful change MUST add a concise bullet under `## [Unreleased]` (`Added`, `Changed`, `Fixed`, `Docs`, `Security`) so humans and future agents always know exactly what changed and why.
2. **Keep bilingual docs in sync.** When changing user-facing docs (`README.md`, `ROADMAP.md`, `CONTRIBUTING.md`), update the matching `.pt-BR.md` file in the same commit/PR.
3. **Keep `llms.txt` and `AGENTS.md` accurate.** When adding a package, CLI command, or architecture doc, update the Architecture Map here and in `llms.txt`.
4. **Never fabricate metrics or platform claims.** Update `docs/reference/platform-support.md` and benchmark tables only with observed measurements and environment context.

## Required Verification Gates

Run all four before committing or opening a PR:

```sh
blood check
blood test
blood lint
blood run auro_cli.main -- doctor
```

All four must pass with zero errors and zero lint findings. Prefer deterministic tests using `provide { std.sys.MemFs, std.sys.Clock.Fixed }` over live host I/O.
