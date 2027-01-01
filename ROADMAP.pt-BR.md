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

### Fase 3 — Ship It *(concluída)*

- **Escopo:** distribuição portátil para Linux e Windows x86_64.
- **Linux:** `.tar.gz` relocável com a biblioteca de renderização incluída, diagnóstico do SDK e teste automatizado de janela. O [app de gorjetas do Lovablood](https://github.com/adirbenyossef/lovablood/pull/115) rodou em uma VM Ubuntu limpa, sem Blood nem wgpu-native no sistema, com confirmação independente em Debian 13 e Fedora 45.
- **Windows:** [`.zip` portátil](https://github.com/pdl-clay/auro-blood/pull/6) com executável, manifesto e arquivo de checksum BLAKE3. A demo Direct3D extraída abriu e fechou na WinBoat sem Blood no `PATH`. Não foi testada em uma instalação limpa do Windows. O ZIP não inclui DLLs de terceiros. No Windows, `auro dev --watch` recompila e reinicia o processo.
- **Critério de saída atingido:** executar os artefatos portáteis extraídos nas duas plataformas. Linux foi verificado em VM limpa; Windows, na VM disponível com `PATH` restrito. Veja a [matriz de suporte](docs/reference/platform-support.md).

#### Trabalho de distribuição adiado

- Formatos nativos: AppImage/DEB/RPM para Linux, `.app`/`.dmg` para macOS e MSI/NSIS para Windows.
- Validação em instalação limpa do Windows e hot reload no mesmo processo quando o Blood suportar a ligação da DLL convidada ao runtime do host.
- `auro-update`: manifestos de release assinados e rollback atômico, condicionados a uma base de cripto/TLS auditada.

### Fase 4 — Extensible

- Host de plugins com capabilities aproveitando `caps`/`grants` do Blood e fronteiras `--emit cdylib`/`dylib`.
- Ponte RPC fora de processo para extensões não confiáveis.
- [Webview opcional no Linux](examples/offline-docs/README.md) para documentação offline empacotada. OAuth fica no navegador do sistema.
- **Critério de saída:** um plugin externo executa sob capabilities restritas sem acesso a serviços de host não concedidos.

### Fase 5 — 1.0

- Congelamento de API alinhado ao marco de estabilidade do Blood.
- Auditoria de segurança das fronteiras de hot reload, plugins e updater.
- Gates de regressão de performance no CI (cold start, RAM PSS idle, payload binário, latência de reload warm).
