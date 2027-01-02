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

- Gerador de projeto `auro new` e serialização versionada de snapshot (`std.Json`).
- Loop `auro dev` ao vivo usando `pkg/watch` + host `--export-rt` + guest `--emit dylib --state-type`.
- Janela real Vulkan/Metal mantendo `ui.Window` com guarda composta de ABI para `State` + `Msg`/`ui.Scene<Msg>` enquanto recarrega `draw` e `on` no mesmo processo.
- Troca em duas fases (`stage_load` → probe `std.hot.try_with_box_mut` → `commit_active`) com fallback rotulado (`restarted (state restored|reset: ...)`).
- Trace JSON de latência por edição (`generation`, `outcome`, `build_ms`, `swap_ms`, `total_ms`) e testes de integração headless no CI (`ui.FakeShell` + swap real de duas gerações `.so`).
- **Critério de saída:** editar layout/widgets em `ui.View` atualiza uma janela real em < 1 s warm no Linux preservando o estado; mudanças de schema em `State` ou `Msg` disparam restart rotulado limpo.

### Fase 2 — Desktop Parity *(concluída)*

- `auro-desktop`: `DesktopHost` com escopo de capabilities (`open_file`, `save_file`, `notify`, `open_url`, `reveal_path`), camada de produção `LinuxFreedesktop` via ferramentas freedesktop (`zenity`, `notify-send`, `xdg-open`) e dublê determinístico `DesktopHost.Memory`.
- `KeychainHost` com Linux `secret-tool` (Secret Service) e adaptador opcional de Windows Credential Manager em `auro-desktop-windows`; `DesktopHost.Windows` no Windows (scripts PowerShell `-EncodedCommand` com literais entre aspas validados) e autostart pela chave HKCU Run; autostart XDG com guardas de INI/path-traversal, trava linear de single-instance e guardas estritas de URL e caminho.
- `examples/log-viewer`: app de referência com duas janelas (visualizador de logs + configurações) testado de forma headless com `ui.FakeShell` + `DesktopHost.Memory` + `MemFs`.
- Essenciais de desktop: `AppDirs` por aplicação (XDG no Linux + AppData no Windows), diálogos nativos `message`/`ask`/`confirm` nos dois backends, `AppStore` tipado com persistência JSON atômica, detecção de tema/locale do SO e validação de deep links de esquema próprio com instalação de handler XDG no Linux e renderização de registro HKCU no Windows (`REG-102`–`REG-106`, Windows `REG-103w`).
- **Adiado:** entrega de argumentos de deep link em runtime no app de referência, bandeja do sistema (tray), atalhos globais, XDG Portals via D-Bus e camadas `DesktopHost` para macOS.
- **Critério de saída atingido:** o app de referência com duas janelas exercita abrir arquivos, notificações, autostart e config persistida em modo headless.

### Fase 3 — Ship It *(concluída)*

- **Escopo:** distribuição portátil para Linux e Windows x86_64.
- **Linux:** `.tar.gz` relocável com a biblioteca de renderização incluída, diagnóstico do SDK e teste automatizado de janela. O [app de gorjetas do Lovablood](https://github.com/adirbenyossef/lovablood/pull/115) rodou em uma VM Ubuntu limpa, sem Blood nem wgpu-native no sistema, com confirmação independente em Debian 13 e Fedora 45.
- **Windows:** [`.zip` portátil](https://github.com/pdl-clay/auro-blood/pull/6) com executável, manifesto e arquivo de checksum BLAKE3. A demo Direct3D extraída abriu e fechou na WinBoat sem Blood no `PATH`. Não foi testada em uma instalação limpa do Windows. O ZIP não inclui DLLs de terceiros. No Windows, `auro dev --watch` recompila e reinicia o processo.
- **Atualizações assinadas:** o `auro-update` verifica assinaturas Ed25519 destacadas sobre os bytes exatos do manifesto, confere tamanho e digest BLAKE3 dos artefatos, prepara instalações atomicamente e faz rollback via ponteiro de estado atômico; `auro bundle --emit-update-manifest <latest.json>` mescla feeds multiplataforma atomicamente (com assinatura opcional do artefato), e `auro update verify|install|rollback|status|keygen|sign|check|download` expõe os fluxos na CLI. `UpdateTransport` oferece uma fronteira HTTPS limitada (dublê `Memory` + transporte `curl` da CLI que rejeita protocolos/redirecionamentos não HTTPS), e o `auro-update` adiciona extração ZIP segura em Blood puro com limites de caminho/symlink/tamanho/número de entradas/CRC/DEFLATE (`REG-110`–`REG-114`). A criptografia Ed25519/BLAKE3 do Blood `0.0.28` é pré-alpha/não auditada.
- **Critério de saída atingido:** executar os artefatos portáteis extraídos nas duas plataformas. Linux foi verificado em VM limpa; Windows, na VM disponível com `PATH` restrito. Veja a [matriz de suporte](docs/reference/platform-support.md).

#### Trabalho de distribuição adiado

- Formatos nativos: `.tar.gz`, `.deb` (`--deb`), `.rpm` (`--rpm`), `.pkg.tar.zst` (`--arch-pkg`), AppImage (`--appimage` via `appimagetool`/`APPIMAGETOOL`) e Flatpak em arquivo único (`--flatpak` via `flatpak`/`FLATPAK`) para Linux; `.zip` portátil, `setup.exe` autoextraível (`--installer`), NSIS (`--nsis` via `makensis`/`MAKENSIS`) e MSI (`--msi` via WiX v3 `candle.exe`/`light.exe`) para Windows estão disponíveis via `auro bundle`. `.app`/`.dmg` para macOS continuam adiados.
- Validação em instalação limpa do Windows e hot reload no mesmo processo quando o Blood suportar a ligação da DLL convidada ao runtime do host.
- Uma base criptográfica/TLS auditada para o `auro-update` continua adiada; a criptografia do Blood `0.0.28` é pré-alpha/não auditada. O próprio `latest.json` não tem assinatura destacada verificada pelo pacote, e o transporte de atualização depende do binário `curl` do sistema como buscador HTTPS.

### Fase 4 — Extensible *(concluída)*

- **Fronteiras de plugins:** o `auro-plugin` executa um plugin externo explícito sob Bubblewrap, com namespaces privados, ambiente limpo, descritores herdados do host cercados e RPC JSON versionado e limitado sobre stdio no Linux, e oferece paridade no Windows via processo filho com ambiente restrito contendo apenas `SYSTEMROOT`. Apenas o método concedido `log.input` retorna dados; métodos não concedidos são negados. Veja [examples/log-format-plugin](examples/log-format-plugin/README.md).
- **Plugins nativos confiáveis:** o `auro-plugin-native` carrega um `cdylib` Blood selecionado por caminho absoluto através de uma ABI C versionada no Linux glibc (`dlopen`) e no Windows (`LoadLibraryW`), com validação estrita de caminho por SO e sem descarregar até o fim do processo. Código nativo executa com os privilégios do host; use o caminho RPC isolado para extensões não confiáveis. Veja [examples/native-log-format-plugin](examples/native-log-format-plugin/README.md).
- **[Webview opcional no Linux](examples/offline-docs/README.md):** exibe documentação offline empacotada em um helper separado GTK 4 + WebKitGTK 6 sem adicionar dependência de webview ao build do app. O helper usa sessão efêmera, CSP restritiva, política de navegação fail-closed e nenhum script ou ponte com o host; OAuth fica no navegador do sistema.
- **Critério de saída atingido:** `scripts/test-plugin-rpc.sh` executa um plugin externo sob capabilities restritas sem acesso a serviços de host não concedidos, incluindo negação de RPC, sistema de arquivos, descritores cercados, ambiente e rede loopback. `scripts/test-plugin-native.sh` e `scripts/test-webview-docs.sh` verificam as outras fronteiras.

#### Trabalho de extensibilidade adiado

- Instaladores de plugins, descoberta, assinatura/revogação e UI de permissões. A referência RPC no Linux não é uma auditoria de segurança de sandbox nem limite rígido de CPU/memória; o caminho RPC no Windows é isolamento por processo filho com ambiente restrito, não um sandbox de SO.
- Plugins nativos atualmente exigem um caminho absoluto confiável explícito.

### Fase 5 — 1.0

- Congelamento de API alinhado ao marco de estabilidade do Blood.
- Auditoria de segurança das fronteiras de hot reload, plugins e updater; a revisão inicial, os endurecimentos de plugin/hot reload/desktop/CLI/manifesto de bundle e a matriz de ameaças de rede/extração do updater estão em [docs/architecture/security-boundaries.md](docs/architecture/security-boundaries.md). Isto não é uma auditoria completa de segurança, e a criptografia do Blood `0.0.28` continua pré-alpha/não auditada.
- Gates de regressão de performance no CI: orçamentos Tier-2 para o primeiro ciclo de `auro dev` (`dev_reload_ms`), cold start do pacote (`cold_start_ms`), payload binário (`binary_payload_bytes`) e RAM PSS idle (`idle_pss_kb`) via `scripts/check-perf.py`.
