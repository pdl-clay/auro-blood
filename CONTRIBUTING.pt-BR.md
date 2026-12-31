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

3. Verificações puras do workspace Blood exigem Clang 16+. Para desenvolvimento com janela GPU nativa no Linux (Fase 1+), instale Clang 19+, driver Vulkan, bibliotecas de desenvolvimento Wayland/XCB/xkbcommon/FreeType/HarfBuzz/Fontconfig e `wgpu-native v29`. Rode `blood run auro_cli.main -- doctor` para diagnosticar seu ambiente.

---

## Fluxo de Trabalho e Pull Requests

- **PRs pequenos e focados.** Uma funcionalidade, correção ou refatoração por PR.
- **Pinning do compilador.** Não altere `toolchain` em `workspace.blood` dentro de PRs não relacionados; atualizações do compilador acontecem em PRs dedicados usando `blood rewrite`.
- **Testes obrigatórios.** Adicione testes determinísticos (`*_tests.blood` ou blocos `test`) para toda mudança de comportamento. Prefira `provide` com serviços em memória (`std.sys.MemFs`, `std.sys.Clock.Fixed`) para manter a suíte rápida e offline.
- **Atualize o `CHANGELOG.md`.** Adicione uma entrada concisa em `## [Unreleased]` para PRs de feature, correção, quebra ou documentação (PRs puramente de chore, CI ou Dependabot são isentos).
- **Verifique antes de enviar:**

  ```sh
  blood check
  blood test
  blood lint
  blood run auro_cli.main -- doctor
  ```

- **Documentação bilíngue.** Documentos da raiz (`README*`, `ROADMAP*`, `CONTRIBUTING*`, `CODE_OF_CONDUCT*`, `SECURITY.md`) são bilíngues EN + PT-BR; especificações técnicas em `docs/**` ficam em inglês canônico. Mantenha os dois idiomas sincronizados ao editar docs da raiz.

---

## Licença das Contribuições

O Auro-Blood é licenciado sob licença dupla [MIT](LICENSE-MIT) e [Apache-2.0](LICENSE-APACHE). Salvo declaração explícita em contrário, qualquer contribuição submetida intencionalmente para inclusão no Auro-Blood é licenciada sob o mesmo modelo duplo, sem termos ou condições adicionais.
