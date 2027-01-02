# Contribuindo com o Auro-Blood

[English](CONTRIBUTING.md) · **Português (Brasil)**

Obrigado pelo interesse em contribuir com o **Auro-Blood**, um projeto brasileiro de código aberto para aplicações desktop nativas na linguagem [Blood](https://blood-lang.org). Contribuições, issues e discussões são bem-vindas tanto em **Português (Brasil)** quanto em **Inglês**.

---

## Código de Conduta

Toda participação neste projeto segue o nosso [Código de Conduta](CODE_OF_CONDUCT.pt-BR.md) ([EN](CODE_OF_CONDUCT.md)).

---

## Configuração do Ambiente

1. Instale a toolchain pinada do Blood (`0.0.28`) diretamente em um único passo:

   ```sh
   curl -fsSL https://blood-lang.org/install.sh | sh -s -- --version 0.0.28
   export PATH="$HOME/.blood/bin:$PATH"
   blood toolchain default 0.0.28
   ```

2. Clone e verifique o workspace:

   ```sh
   git clone https://github.com/pdl-clay/auro-blood
   cd auro-blood
   blood check
   blood test
   ```

3. Verificações puras do workspace Blood exigem Clang 16+. Para desenvolvimento com janela GPU nativa no Linux, instale Clang 19+, driver Vulkan, bibliotecas de desenvolvimento Wayland/XCB/xkbcommon/FreeType/HarfBuzz/Fontconfig e `wgpu-native v29`. Rode `blood run auro_cli.main -- doctor` para diagnosticar seu ambiente.
4. **Linux (`x86_64`) e Windows (`x86_64`) são alvos de primeira classe com igual prioridade.** Toda mudança de comportamento deve funcionar nos dois; uma mudança só para Linux é incompleta salvo se documentada explicitamente como exclusiva de Linux. No Windows, verifique com `blood check`, `blood lint`, `blood test --guard`, `blood test --release --guard --seeds 0:64` e `scripts/test-windows.ps1`.

---

## Fluxo de Trabalho e Pull Requests

- **PRs pequenos e focados.** Uma funcionalidade, correção ou refatoração por PR.
- **Pinning do compilador.** Não altere `toolchain` em `workspace.blood` dentro de PRs não relacionados; atualizações do compilador acontecem em PRs dedicados usando `blood rewrite`.
- **Testes obrigatórios.** Adicione regressões determinísticas às suítes append-only `packages/*/regression_tests.blood` para toda mudança de comportamento, seguindo o fluxo `RED -> GREEN -> LOCK` (aplicado por `scripts/check-policy.py`, que rejeita edições que removem ou enfraquecem asserções existentes). Prefira `provide` com serviços em memória (`std.sys.MemFs`, `std.sys.Clock.Fixed`) para manter a suíte rápida e offline.
- **Atualize o `CHANGELOG.md`.** Adicione uma entrada concisa em `## [Unreleased]` para PRs de feature, correção, quebra ou documentação (PRs puramente de chore, CI ou Dependabot são isentos).
- **Verifique antes de enviar:**

  ```sh
  python3 scripts/check-policy.py --base origin/main
  blood check
  blood lint
  blood test --guard
  blood test --release --guard --seeds 0:64
  blood test --asan
  blood run auro_cli.main -- doctor
  ```

  Rode os scripts E2E relevantes à sua mudança: `scripts/test-hot-reload.sh`, `scripts/test-bundle.sh`, `scripts/test-desktop-autostart.sh`, `scripts/test-gpu-bundle.sh`, `scripts/test-plugin-rpc.sh`, `scripts/test-plugin-native.sh`, `scripts/test-webview-docs.sh`, `scripts/test-perf.sh` e `scripts/test-windows.ps1` no Windows.

- **Documentação bilíngue.** Documentos da raiz (`README*`, `ROADMAP*`, `CONTRIBUTING*`, `CODE_OF_CONDUCT*`, `SECURITY.md`) são bilíngues EN + PT-BR; especificações técnicas em `docs/**` ficam em inglês canônico. Mantenha os dois idiomas sincronizados ao editar docs da raiz.

---

## Licença das Contribuições

O Auro-Blood é licenciado sob licença dupla [MIT](LICENSE-MIT) e [Apache-2.0](LICENSE-APACHE). Salvo declaração explícita em contrário, qualquer contribuição submetida intencionalmente para inclusão no Auro-Blood é licenciada sob o mesmo modelo duplo, sem termos ou condições adicionais.
