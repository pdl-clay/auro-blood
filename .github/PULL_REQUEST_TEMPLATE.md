## Summary / Resumo

<!-- What does this PR change and why? / O que este PR muda e por quê? -->

## Regression & Safety Checklist / Prevenção de Regressão

- [ ] **Bugfixes:** Reproduced with a failing `REG-NNN` test in `packages/*/regression_tests.blood` (or `scripts/test-hot-reload.sh`) **before** applying the fix (`RED -> GREEN -> LOCK`)
- [ ] **No weakened tests:** Zero existing `REG-NNN` tests or assertions deleted, `@skip`ped, or relaxed
- [ ] `python3 scripts/check-policy.py --base origin/main` & `python3 scripts/build-docs.py`
- [ ] `blood check` & `blood lint`
- [ ] `blood test --guard` & `blood test --release --guard --seeds 0:64` & `blood test --asan`
- [ ] `./scripts/test-hot-reload.sh` (Tier-2 4-gen `.so` swap + `>= 24B` `.rodata` + `abi_mismatch`)
- [ ] `CHANGELOG.md` updated under `## [Unreleased]` *(exempt for pure chore/CI/Dependabot PRs)*
- [ ] Bilingual root docs synced if user-facing (`README*`, `ROADMAP*`, `CONTRIBUTING*`, `CODE_OF_CONDUCT*`) and `AGENTS.md` / `llms.txt` updated if architecture changed
