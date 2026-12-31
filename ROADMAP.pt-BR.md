# Roadmap do Auro-Blood

> O modelo de app do Tauri. A UI nativa em GPU do Blood. Hot reload de view de verdade. Zero webview.

**Português (Brasil)** · [English](ROADMAP.md)

Documento vivo. As fases são encerradas quando seus critérios de saída são verificados na prática, não por datas arbitrárias no calendário.

---

## Tese Central

O `pkg/ui` do Blood já entrega renderização nativa em GPU, widgets e testes headless de fábrica, e o compilador entrega checagem incremental (< 100 ms) e hot reload nativo com `--export-rt` / `--emit dylib`. O que falta é o **framework de aplicação desktop** por cima disso:

- `auro dev` pronto com hot reload no nível da view e fallback de restart com snapshot.
- Provisionamento automático da toolchain GPU (`auro doctor` para `wgpu-native` + `BLOOD_CC` no Linux).
- Paridade de sistema operacional (especialmente XDG Desktop Portals no Linux, onde `ui.desktop` hoje é stub).
- Empacotamento multiplataforma e atualizações assinadas.

---

## Estratégia de Pinning do Compilador (`0.0.x`)

O Blood lança versões com breaking changes muito rápido durante o `0.0.x`. Para manter o desenvolvimento previsível:

1. O `workspace.blood` fixa uma versão exata de `toolchain` (atualmente `"0.0.28"`).
2. Atualizações de toolchain ocorrem em PRs dedicados usando `blood rewrite --to X.Y.Z` após CI verde.
3. Nenhum fork direto de `pkg/ui` ou `std`.

---

## Fases

### Fase 0 — Foundations *(concluída)*

- Governança open-source completa (documentação bilíngue PT-BR/EN, licença dupla MIT/Apache-2.0, templates de issue/PR, CI).
- Workspace Blood pinado com três pacotes fundamentais:
  - `packages/auro-core`: validação de `AppConfig`, `SnapshotRestoreOutcome`, labels de restart e constantes de versão.
  - `packages/auro-hot`: `GenerationTable` (`stage_load` / `commit_active`), classificação `ReloadOutcome` de probe ABI e política segura de retenção `.rodata`.
  - `packages/auro-cli`: ponto de entrada da CLI (`auro_cli.main` -> `u8`) com `doctor`, `version` e `help`.
- **Critério de saída:** `blood check`, `blood test`, `blood lint` e `blood run auro_cli.main -- doctor` passam limpos no Linux e no CI.

### Fase 1 — Hot Native *(concluída)*

- Gerador de projeto `auro new` e serialização versionada de snapshot (`std.Json` / `bind.Pack`).
- Loop `auro dev` ao vivo usando `pkg/watch` + host `--export-rt` + guest `--emit dylib --state-type`.
- Janela real Vulkan/Metal mantendo `ui.Window` com guarda composta de ABI para `State` + `Msg`/`ui.Scene<Msg>` enquanto recarrega `draw` e `on` no mesmo processo.
- Troca em duas fases (`stage_load` → probe `std.hot.try_with_box_mut` → `commit_active`) com fallback rotulado (`restarted (state restored|reset: ...)`).
- Trace JSON de latência por edição (`save -> build -> swap -> frame`) e testes de integração headless no CI (`ui.FakeShell` + swap real de duas gerações `.so`).
- **Critério de saída:** editar layout/widgets em `ui.View` atualiza uma janela real em < 1 s warm no Linux preservando o estado; mudanças de schema em `State` ou `Msg` disparam restart rotulado limpo.

### Fase 2 — Desktop Parity *(concluída)*

- `auro-desktop`: serviços de desktop com escopo de capabilities envolvendo `ui.desktop` no macOS/Windows e preenchendo as lacunas do Linux via XDG Desktop Portals (diálogos de arquivo, notificações, Secret Service/keychain).
- Trava de single-instance, bandeja do sistema (tray), autostart, deep links e atalhos globais.
- Dublês de teste determinísticos (`Host.Memory`) para cada serviço de plataforma.
- **Critério de saída:** um app de referência com duas janelas (visualizador de logs + configurações) roda no Linux e macOS com abrir/salvar arquivos, notificações e config persistida.

### Fase 3 — Ship It *(em andamento)*

- Marco Linux x86_64: `.tar.gz` relocável com GPU, diagnóstico do SDK e teste automatizado da janela. Antes de uma prévia para Linux, validar o artefato em um sistema limpo, sem Blood nem wgpu-native instalado no sistema.

- `auro-bundle`: empacota binários nativos + bibliotecas compartilhadas necessárias (`libwgpu_native.so` com `$ORIGIN`/sibling `rpath` aplicado via `patchelf`/`install_name_tool` ou `BLOOD_CC`, já que o manifesto do Blood restringe `ld_flags` `-rpath` a diretórios de sistema) em AppImage/deb/rpm (Linux), `.app`/`.dmg` (macOS) e MSI/NSIS (Windows assim que o alvo sair de experimental no Blood).
- `auro-update`: manifestos de release assinados e rollback atômico (condicionado a cripto/TLS auditados ou `tls.awslc` / `crypto.awslc`).
- **Critério de saída:** `auro bundle` gera um artefato relocável testado em container/VM limpa sem Blood ou `wgpu-native` pré-instalados.

### Fase 4 — Extensible

- Host de plugins com capabilities aproveitando `caps`/`grants` do Blood e fronteiras `--emit cdylib`/`dylib`.
- Ponte RPC fora de processo para extensões não confiáveis.
- Escape hatch opcional e isolado de webview (apenas OAuth / documentação embutida).
- **Critério de saída:** um plugin externo executa sob capabilities restritas sem acesso a serviços de host não concedidos.

### Fase 5 — 1.0

- Congelamento de API alinhado ao marco de estabilidade do Blood.
- Auditoria de segurança das fronteiras de hot reload, plugins e updater.
- Gates de regressão de performance no CI (cold start, RAM PSS idle, payload binário, latência de reload warm).
