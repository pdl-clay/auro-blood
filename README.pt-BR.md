# Auro-Blood

<img src="assets/auro-blood.svg" alt="Um caranguejo vermelho virando uma gota de sangue" width="96" height="96">

[![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT%20OU%20Apache--2.0-blue?style=flat-square)](#licença)
[![Status](https://img.shields.io/badge/status-pr%C3%A9--alpha-orange?style=flat-square)](#status)
[![Blood](https://img.shields.io/badge/blood-0.0.28-crimson?style=flat-square)](https://blood-lang.org)
[![Listado no blood.so](https://blood.so/badges/pdl-clay--auro-blood.svg)](https://blood.so/project/pdl-clay--auro-blood/?utm_source=github&utm_medium=badge)
[![Plataformas](https://img.shields.io/badge/plataformas-Linux%20%7C%20Windows%20x86__64-lightgrey?style=flat-square)](docs/reference/platform-support.md)
[![Projeto Brasileiro](https://img.shields.io/badge/projeto-Brasileiro%20%F0%9F%87%A7%F0%9F%87%B7-009c3b?style=flat-square)](#projeto-brasileiro-de-código-aberto)

[English](README.md) · **Português (Brasil)**

[Site oficial](http://auro.bloodpkgs.org/) · [Documentação online](http://auro.bloodpkgs.org/docs/)

**O modelo de app do Tauri. A UI nativa em GPU do Blood. Hot reload de view de verdade. Zero webview.**

Auro-Blood é um framework de aplicações desktop nativas para a linguagem [Blood](https://blood-lang.org) — projeto irmão do [Auro (Rust + GPUI)](https://github.com/pdl-clay/auro). Ele constrói a camada de aplicação que falta em cima do `pkg/ui` oficial do Blood: hot reload ao vivo no nível da view (`auro dev`), diagnóstico da toolchain GPU (`auro doctor`), pacotes relocáveis para Linux (`auro bundle`), gerenciamento de ciclo de vida e single-instance, snapshots de estado e serviços nativos de desktop onde o `ui.desktop` ainda é incompleto — serviços de desktop no Linux via ferramentas freedesktop (`zenity`, `notify-send`, `xdg-open`), diálogos nativos, `AppDirs` por aplicação (XDG/AppData), `AppStore` atômico, detecção de tema/locale, autostart XDG, registro de handlers de deep link, Secret Service e keychain opcional no Windows Credential Manager, guardas estritas de URL e caminho, e hosts de RPC/loader nativo de plugins no Linux e no Windows.

> [!NOTE]
> ### 🇧🇷 Projeto Brasileiro de Código Aberto
> **O Auro-Blood é um projeto orgulhosamente brasileiro**, concebido e mantido no Brasil por [`pdl-clay`](https://github.com/pdl-clay) e contribuidores da comunidade. Toda a documentação principal, roadmaps e políticas de contribuição são mantidos em **Português (Brasil)** e **Inglês**. Issues, PRs e discussões são bem-vindos nos dois idiomas.

---

## Status

**Pré-alpha inicial — projetando e construindo em público.**

Como o próprio Blood está em pré-alpha acelerado (`0.0.x`), o Auro-Blood fixa explicitamente a versão do compilador em `workspace.blood` (`toolchain: "0.0.28"`) e atualiza em lotes controlados usando `blood rewrite`.

| Fase | Codinome | Estado |
|---|---|---|
| 0 | Foundations | **concluída** |
| 1 | Hot Native | **concluída** |
| 2 | Desktop Parity | **concluída** |
| 3 | Ship It | **concluída** *(pacotes portáteis para Linux e Windows)* |
| 4 | Extensible | **concluída** *(fronteiras de plugins Linux/Windows, loader nativo, webview opcional)* |
| 5 | 1.0 | planejada |

Roadmap completo e critérios de conclusão: [ROADMAP.pt-BR.md](ROADMAP.pt-BR.md) · [ROADMAP.md](ROADMAP.md).

---

## Por que o Auro-Blood existe

O `pkg/ui` do Blood já entrega um renderer acelerado por GPU, widgets (`ui.kit`), animações por molas (`motion`) e testes de UI sem janela (`ui.FakeShell`). O que ele ainda **não** entrega é o **framework de aplicação** necessário para desenvolver e distribuir um produto desktop real:

- **Sem servidor `dev` com hot reload pronto:** o Blood fornece `--export-rt`, `--emit dylib`, `std.hot` e `pkg/watch` como primitivas de baixo nível, não como um loop pronto de salvar-e-ver.
- **Setup manual de GPU no Linux:** compilar um app `pkg/ui` no Linux hoje exige baixar o `wgpu-native v29` manualmente e criar um wrapper `BLOOD_CC` para o Clang.
- **Integração de desktop incompleta:** o `ui.desktop` hoje é um stub `Unsupported` no Linux (sem diálogos de arquivo, notificações ou keychain).
- **Lacunas no ecossistema de pacotes nativos:** `.app`/`.dmg` para macOS e uma base criptográfica/TLS auditada para atualizações continuam fora do escopo atual; o Auro-Blood cobre Linux `.tar.gz`/`.deb`/`.rpm`/`.pkg.tar.zst`/`.AppImage`/`.flatpak` e Windows `.zip`/`setup.exe` autoextraível/NSIS/MSI, além de feeds de atualização assinados e verificação/download de atualizações via HTTPS.

O Auro-Blood resolve exatamente essa camada, sem forkear o `pkg/ui`.

### Comparação medida (Linux x86_64 · Wayland/niri · 02/01/2027)

| Métrica | Electron `45.8.3` | Tauri v2 `2.13.1` | Auro-Blood (`pkg/ui`, Blood `0.0.28`) |
|---|---|---|---|
| Renderer | Chromium | WebKitGTK 4.1 do sistema | **GPU nativo (`wgpu` / Vulkan / D3D12)** |
| Binário release | `224,7 MiB` | `4,75 MiB` | **`1,33 MiB`** *(1,47 MiB empacotado)* |
| Pacote descomprimido | `272,6 MiB` | `4,75 MiB` *(+ ~150 MB de WebKitGTK do sistema)* | **`10,4 MiB`** *(inclui 8,90 MiB de `libwgpu_native.so`)* |
| Pacote comprimido (`.tar.gz`) | `120,3 MiB` | **`1,76 MiB`** *(requer WebKitGTK do sistema)* | **`3,81 MiB`** *(GPU autocontido)* |
| RAM idle (PSS da árvore completa de processos, mediana de 3 execuções) | `272,5 MiB` *(7 procs)* | `312,7 MiB` *(3 procs)* | **`122,2 MiB`** *(1 proc)* |
| Cold start (spawn → janela mapeada, mediana de 5 execuções) | `437 ms` | **`172 ms`** | **`210 ms`** |
| Typecheck warm (edição de 1 linha) | — | — | **`79 ms`** *(Blood `0.0.28`)* |
| Hot reload dylib warm (lógica / view UI completa) | — | — | **`196–231 ms`** *(lógica)* · **`693 ms`** *(ajuste de view)* |

*Medido diretamente nesta máquina em 02/01/2027: Linux `7.4.0-2-cachyos` x86_64, AMD Ryzen 5 5600H, Mesa 26.3.3 / Vulkan, Wayland `niri 26.04` (tile de todas as três janelas na mesma geometria `928×1004`; cada app solicitou 800×600). Cada app é o mesmo GUI mínimo com contador e alternância Dark/Light. PSS soma a árvore completa de processos via `/proc/<pid>/smaps_rollup` após 3 s em idle (mediana de 3 execuções); cold start é spawn → evento de janela mapeada no compositor (mediana de 5 execuções). O Tauri linka dinamicamente WebKitGTK 4.1/GTK3 do sistema (~150 MB de bibliotecas compartilhadas fora do tarball), enquanto o Auro-Blood empacota `libwgpu_native.so` e o Electron empacota Chromium + Node.js. As linhas de typecheck/hot reload warm são capacidades exclusivas do Blood; Electron/Tauri não têm caminho equivalente de recarga warm de dylib (`—`).*

---

## Arquitetura

```text
+-------------------------------------------------------------------+
|  auro-cli      new · dev · doctor · bundle · update               |
+-------------------------------------------------------------------+
|  auro-core     Contrato App · Config · Lifecycle · State Snapshot |
+-----------------------------+-------------------------------------+
|  auro-hot                   |  auro-desktop (Fase 2)              |
|  Host loader (--export-rt)  |  LinuxFreedesktop (zenity/notify-   |
|  ABI guard (--emit dylib)   |    send/xdg-open)                   |
|  Mapa de gerações (rodata)  |  Keychain (Linux Secret Service +   |
|                             |    Windows Credential Mgr opcional) |
|                             |  Single-instance · Autostart XDG    |
|                             |  AppDirs · diálogos · AppStore      |
|                             |  Tema/locale · deep links           |
|                             |  Guardas de URL e caminho           |
+-----------------------------+-------------------------------------+
|  Blood stdlib + pkg/ui + ui.app + ui.kit + pkg/watch (upstream)   |
+-------------------------------------------------------------------+
```

### As três decisões que definem o projeto

1. **Hot reload real no nível da view.** Usando `--export-rt`, `--emit dylib --state-type` e `std.hot.try_with_box_mut`, o `auro-hot` recarrega lógica **e** layout `ui.View` no mesmo processo, mantém as gerações antigas do `.so` mapeadas em dev (evitando ponteiros inválidos em `.rodata` no `dlclose`) e cai para restart rotulado com snapshot quando o schema de estado muda.
2. **Capabilities na própria linguagem.** Em vez de reinventar permissões baseadas em strings, o Auro-Blood constrói diretamente sobre o sistema de efeitos tipados (`needs`/`provide`) e `caps`/`grants` do Blood.
3. **Nunca forkear o `pkg/ui`.** Auro-Blood é um *framework de aplicação*, não um toolkit gráfico nem uma engine de CSS. Acompanhamos o `pkg/ui` upstream por uma camada fina de adaptação para sobreviver às atualizações do compilador `0.0.x`.

---

## Início rápido

Pré-requisito: [Blood `0.0.28`](https://blood-lang.org/#get-started) instalado no `PATH`.

```sh
git clone https://github.com/pdl-clay/auro-blood
cd auro-blood
blood check
blood test
blood lint
blood run auro_cli.main -- doctor
```

Para distribuir um app GPU no Linux x86_64, siga o [guia de empacotamento GPU](docs/reference/platform-support.md#bundle-a-linux-gpu-app). O destino precisa das bibliotecas gráficas e do driver do sistema, mas não do Blood nem de uma instalação separada do wgpu-native. Adicione `--deb`, `--rpm`, `--arch-pkg`, `--appimage` ou `--flatpak` ao `auro bundle` para também gerar pacotes instaláveis Debian (`.deb`), RPM (`.rpm`), Arch Linux (`.pkg.tar.zst`), AppImage ou Flatpak em arquivo único com sidecars `.blake3`.

No Windows x86_64, veja [desenvolvimento e ZIPs portáteis](docs/reference/platform-support.md#develop-and-bundle-on-windows). Passe `--installer`, `--nsis` ou `--msi` para também gerar um instalador `.exe` autoextraível, instalador NSIS ou instalador MSI com sidecars `.blake3`; o `auro dev --watch` recompila e reinicia o processo em vez de recarregá-lo no mesmo processo.

Adicione `--emit-update-manifest <latest.json>` (com `--update-url`, opcionalmente `--update-key`/`--update-key-id`/`--update-channel`/`--update-notes`) ao `auro bundle` para construir ou mesclar um feed de atualização multiplataforma; `auro update check <feed> --current <ver> --target <triple>` e `auro update download <feed> --current <ver> --target <triple> --out <dir>` resolvem e verificam atualizações por um transporte HTTPS limitado. Apps desktop ganham `AppDirs` XDG/AppData, diálogos nativos `message`/`ask`/`confirm`, `AppStore` tipado e atômico, detecção de tema/locale e renderização de handlers de deep link no Linux e no Windows; plugins RPC e nativos agora têm paridade no Windows (RPC com ambiente restrito e carregamento `LoadLibraryW` validado).

---

## Documentação

- [Documentação online](http://auro.bloodpkgs.org/docs/)
- [Documentação neste repositório](docs/README.md)
- [Roadmap (PT-BR)](ROADMAP.pt-BR.md) · [Roadmap (EN)](ROADMAP.md)
- [Arquitetura de Hot Reload](docs/architecture/hot-reload.md)
- [Fronteiras de Segurança](docs/architecture/security-boundaries.md)
- [Matriz de Suporte por Plataforma](docs/reference/platform-support.md)
- [Exemplos executáveis](examples/) (`hot-ui`, `log-viewer`, referências de plugin e docs offline)
- [Como Contribuir (PT-BR)](CONTRIBUTING.pt-BR.md) · [Contributing (EN)](CONTRIBUTING.md)
- [Código de Conduta (PT-BR)](CODE_OF_CONDUCT.pt-BR.md) · [Code of Conduct (EN)](CODE_OF_CONDUCT.md)
- [Política de Segurança](SECURITY.md)
- [Changelog](CHANGELOG.md)
- [Tópico no Discord do Blood (`#community-projects`)](https://discord.com/channels/1585068616708128942/1588182069903884378)

---

## Licença

Licenciado sob duas licenças, à sua escolha:

- [Licença MIT](LICENSE-MIT)
- [Apache License, Version 2.0](LICENSE-APACHE)

Salvo declaração explícita em contrário, qualquer contribuição submetida intencionalmente para inclusão no Auro-Blood será licenciada sob o mesmo modelo duplo, sem termos ou condições adicionais.
