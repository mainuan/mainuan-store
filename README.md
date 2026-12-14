<div align="center">

<img src="usr/share/mainuan-store/assets/logo.png" width="128" alt="Mainuan Store Icon"/>

# MAINUAN STORE

![Versão](https://img.shields.io/badge/versão-0.10.2-0fb5c4)
![Licença](https://img.shields.io/badge/licença-GPL--3.0--or--later-blue)
![Plataforma](https://img.shields.io/badge/plataforma-Linux-lightgrey)
![Idiomas](https://img.shields.io/badge/idiomas-PT%20%7C%20BR%20%7C%20EN%20%7C%20FR%20%7C%20ES-0fb5c4)

Centro de software gráfico da distribuição **Mainuan**. Instala, atualiza e remove aplicações a partir de **APT, Flathub (Flatpak), AppImage e ficheiros DEB locais**, e dá destaque às aplicações feitas de raiz para a Mainuan. Mostra as atualizações disponíveis e avisa-te na área de notificações.

</div>

## Screenshots

<div align="center">
  <img src="assets/screenshots/screenshot1.png" width="32%" alt="Início"/>
  <img src="assets/screenshots/screenshot2.png" width="32%" alt="Início com banners rotativos e menu reduzido"/>
  <img src="assets/screenshots/screenshot3.png" width="32%" alt="Explorar por categorias"/>
</div>
<div align="center">
  <img src="assets/screenshots/screenshot4.png" width="32%" alt="Atualizações"/>
  <img src="assets/screenshots/screenshot5.png" width="32%" alt="AppImage instalados"/>
</div>

## Funcionalidades

- **Pesquisa e instalação** em APT, Flatpak e AppImage, na mesma lista.
- **Instalar ficheiros** `.deb` e `.AppImage` com duplo clique.
- **Recomendamos**: as 9 apps exclusivas Mainuan.
- **Em Destaque**: as apps mais descarregadas (Flatpak, APT, AppImage), com base no ranking global do Flathub.
- **Início por categorias**, com 6 apps em cada; ao clicar na categoria aparecem todas.
- **Atualizações** de APT, Flatpak, AppImage e das apps Mainuan (pelas releases do GitHub), com notificação no sistema logo no arranque.
- **Procurar atualizações sem palavra-passe**, com mensagem de progresso.
- **Sem palavra-passe de administrador** para os utilizadores administradores (regra do polkit).
- **Barra de progresso** de 0 a 100 % ao instalar e remover apps.
- **Repositório oficial mais rápido** (automático, com cópia de segurança; pode desligar-se em Definições).
- **A própria loja atualiza-se** quando há uma nova release em [github.com/mainuan/mainuan-store](https://github.com/mainuan/mainuan-store).
- **Avisos de atualizações:** ícone na área de notificações com o número de atualizações disponíveis (pode ser desativado nas Definições).
- **AppImage:** instala um ficheiro AppImage escolhendo-o ou **arrastando-o para a janela**, integra-o no menu e atualiza-o a partir de um URL do GitHub, GitLab, Codeberg ou ligação direta.
- **Ficheiros DEB e AppImage:** a Mainuan Store abre-os com duplo clique no gestor de ficheiros.
- **Definições:** fonte padrão, repositórios APT e Flatpak (incluindo adicionar um `.flatpakrepo`), atualizações de firmware (LVFS) e aviso de atualizações.
- **Menu lateral reduzido ou expandido:** a tua escolha fica guardada.
- **Multilingue:** português (PT), português (BR), inglês, francês e espanhol.

### Segurança

As operações que precisam de administrador passam por **polkit (`pkexec`)** e por um programa auxiliar (`helper.py`) que só aceita uma lista restrita de comandos e argumentos, e recusa tudo o resto.

## Feito para o Mainuan

Aplicações exclusivas, instaladas e atualizadas a partir das *releases* do GitHub de cada projeto:

| Aplicação | Categoria | Descrição |
|---|---|---|
| **Mainuan Kernel Installer** | Sistema | Instala e gere kernels Linux em poucos cliques. |
| **Mainuan Otimizador** | Sistema | Otimiza e limpa o teu sistema Mainuan. |
| **Mainuan Webapp Manager** | Internet | Transforma sites em aplicações de ambiente de trabalho. |
| **Mainuan AppImage Manager** | Sistema | Gere e integra aplicações AppImage. |
| **Mainuan GRUB Editor** | Sistema | Edita o menu de arranque GRUB graficamente. |
| **Mainuan Audio Player** | Multimédia | Leitor de música simples e elegante. |
| **Mainuan Video Player** | Multimédia | Leitor de vídeo baseado no mpv. |
| **Mainuan Gerenciador Tarefas** | Sistema | Gerenciador do sistema. |
| **Mainuan Limpeza** | Sistema | Limpeza do sistema. |

## Requisitos

- Distribuição baseada em **Debian/Ubuntu** (APT e `dpkg`) com **polkit** (`pkexec`)
- Python 3.10 ou superior
- PySide6 (`python3-pyside6.*`), `python3-dbus`, `libqt6svg6` e os módulos QML do Qt 6 (Quick, Controls, Layouts, Window e Dialogs)
- Recomendados: `flatpak`, `fwupd`, `python3-yaml`, `libfuse2t64` (ou `libfuse2`) e `desktop-file-utils`

## Instalação

Descarrega o ficheiro `.deb` mais recente na página de [Releases](../../releases) e instala:

```bash
sudo apt install ./mainuan-store_0.10.2_all.deb
```

Depois abre **Mainuan Store** no menu de aplicações, ou executa no terminal:

```bash
mainuan-store
```

## Compilar o pacote a partir do código

```bash
git clone https://github.com/mainuan/mainuan-store.git
cd mainuan-store
stage=$(mktemp -d)
cp -a DEBIAN etc usr "$stage"/
find "$stage" -name __pycache__ -prune -exec rm -rf {} +
dpkg-deb --root-owner-group --build "$stage" mainuan-store_0.10.2_all.deb
rm -rf "$stage"
```

## Estrutura do projeto

```text
mainuan-store/
├── DEBIAN/                  # control, postinst, postrm
├── etc/polkit-1/rules.d/    # regra do polkit do helper.py
├── usr/
│   ├── bin/                 # mainuan-store e mainuan-store-tray
│   ├── lib/systemd/user/    # temporizador e serviço da verificação de atualizações
│   └── share/
│       ├── applications/, doc/, icons/
│       └── mainuan-store/   # código Python (main, backend, helper, tray, appimage_core, strings),
│                            # interface QML, dados (apps.json, catalog.json), banners e imagens
├── assets/screenshots/
├── CHANGELOG.md
├── LICENSE
└── README.md
```

## Banners de publicidade

Para mostrar um banner no Início basta colocar a imagem (1920 × 384 px, JPG, PNG ou WEBP) em `usr/share/mainuan-store/banners/`, compilar o pacote e atualizar a app. Vê as instruções completas em [`LEIA-ME.txt`](usr/share/mainuan-store/banners/LEIA-ME.txt).

## Aviso de atualizações

O `mainuan-store-updates.timer` (unidade de utilizador do systemd, ligada a `graphical-session.target`) corre `mainuan-store-tray` 5 minutos após o início da sessão e depois a cada 3 horas. Sem atualizações, termina de imediato; com atualizações, mostra a notificação e o ícone na bandeja até ficarem instaladas. Para o desligar, desmarca o aviso nas Definições da loja (ou `systemctl --user mask mainuan-store-updates.timer`).

## Licença

Distribuído sob a licença **GPL-3.0 ou posterior**. Vê o ficheiro [LICENSE](LICENSE).

## Autor

**David Caixinha** — tugatechlabDC

## [0.10.2] - 2026-12-14

### Alterado
- A janela aberta deixa de consultar o tema a cada 3 segundos, o idioma a cada 5 e a cor de destaque a cada 15: o tema segue os sinais do Qt, e a cor do ícone, as alterações ao `kdeglobals` do KDE, ao dconf do GNOME e ao ficheiro `~/.config/mainuan-store/icon-color`.
- O idioma é o da sessão, lido ao abrir a janela. A consulta a cada 5 segundos nunca o mudava: as variáveis `LANG`/`LANGUAGE` da sessão têm prioridade e não mudam com a janela aberta.
- O identificador da notificação de atualizações passa a viver na sessão (`$XDG_RUNTIME_DIR`): os identificadores recomeçam em cada sessão, e um antigo podia fechar a notificação de outro programa.
- A bandeja só substitui a notificação que ela própria criou.

### Corrigido
- Já não aparece no registo um aviso do QML por cada app sem ícone: a loja mostra a inicial sem pedir ao fornecedor o ícone em falta.
- Versão 0.10.2.

## [0.10.1] - 2026-12-14

### Corrigido
- Clicar na notificação de atualizações volta a abrir a loja na página **Atualizações**. O Plasma só entrega o clique à ligação D-Bus que criou a notificação; a bandeja passa a criá-la e a ouvir o clique pela mesma ligação (`python3-dbus`).
- Versão 0.10.1.

## [0.10.0] - 2026-12-13

### Alterado
- **A bandeja só existe enquanto há atualizações:** a verificação passa a ser um temporizador de utilizador do systemd (`mainuan-store-updates.timer`), 5 minutos após o início da sessão e depois a cada 3 horas. Sem atualizações, o processo termina logo (cerca de 0,3 s, sem abrir a bandeja nem a interface); com atualizações, o ícone aparece e sai sozinho quando ficam todas instaladas.
- A verificação em segundo plano usa as listas do APT do sistema (atualizadas pelo `apt-daily`) em vez de correr `apt-get update` a cada 3 horas na pasta do utilizador. Abrir a loja ou **Procurar atualizações** continua a atualizar as listas na hora.
- O clique na notificação chega por D-Bus (QtDBus) em vez de um processo `gdbus monitor` filho, e a bandeja deixa de verificar o ícone a cada 20 segundos: parada, não acorda o processador.
- **Parar avisos de atualizações** na bandeja desliga o temporizador até ao próximo início de sessão; desmarcar o aviso nas Definições desliga-o de vez e fecha já a bandeja visível.
- A loja aberta a partir da bandeja corre num scope próprio do systemd: a bandeja pode terminar sem fechar a loja nem as apps abertas por ela.
- **Procurar atualizações agora**, no menu da bandeja, atualiza as listas do APT antes de procurar.
- Versão 0.10.0.

### Removido
- O arranque automático `/etc/xdg/autostart/mainuan-store-updates.desktop` (substituído pelo temporizador).

## [0.9.0] - 2026-12-10

### Alterado
- **Sem palavra-passe de administrador para nada:** o pacote instala uma regra do polkit (`/etc/polkit-1/rules.d/49-mainuan-store.rules`) que deixa o `helper.py` da loja correr como administrador, sem pedir palavra-passe, aos utilizadores administradores (grupos `sudo`, `admin` ou `wheel`) com sessão local ativa. O `helper.py` continua a aceitar só uma lista fixa de operações. Utilizadores sem grupo de administrador continuam a ver o pedido normal. Também o ativar/desativar repositórios de firmware passa pelo helper.
- A notificação de novas atualizações desaparece logo que as atualizações são instaladas (ou quando há menos atualizações pendentes).
- Instalar e remover apps (APT, Flatpak e AppImage) mostra a barra de progresso de 0 a 100 %. O Flatpak usa a percentagem real (com a contagem de partes, ex.: 2/3); onde não há percentagem real, a barra avança estimada e chega a 100 % quando termina.
- Versão 0.9.0.

### Removido
- A Mainuan Aparência deixa de aparecer em **Recomendamos** e em **Explorar** (continua a receber atualizações se estiver instalada).
- O segundo banner passa a mostrar 9 apps exclusivas (sem a Mainuan Aparência).

## [0.8.0] - 2026-12-09

### Adicionado
- **Palavra-passe de administrador uma só vez por sessão:** ao abrir a loja é pedida uma vez; instalar, remover e atualizar apps ou o sistema deixa de a pedir enquanto a loja estiver aberta. Ao fechar e voltar a abrir, pede de novo (uma vez).
- **Repositório mais rápido (automático):** em silêncio, no máximo uma vez por semana, a loja escolhe o repositório oficial do Ubuntu mais rápido, guarda uma cópia de segurança em `/var/backups/mainuan-store/` e repõe o original se o `apt update` falhar. Pode desligar-se em Definições.
- Mensagem **"A verificar novas atualizações, por favor aguarde"** no meio do ecrã enquanto se procura; depois mostra **"Está tudo atualizado."** ou a lista de atualizações.

### Alterado
- **Procurar atualizações** já não pede palavra-passe: atualiza as listas do APT numa pasta do utilizador (`~/.local/share/mainuan-store/apt`).
- No arranque do sistema, a verificação de atualizações (sistema e apps) é imediata e notifica sempre no centro de notificações, mesmo que já tenha avisado antes.
- Ao abrir a loja, atualiza os repositórios em silêncio e verifica as atualizações.
- Procura de apps mais rápida (APT e Flatpak ao mesmo tempo, menos esperas) e instalação mais rápida (sem novo pedido de autorização em cada operação; `apt` sem descarregar traduções).

## [0.7.1] - 2026-11-29

### Adicionado
- Coluna **Em Destaque** no Início, por baixo de "Recomendamos": apps Flatpak, APT e AppImage mais descarregadas no mundo (ranking global do Flathub; sem rede usa uma lista incluída na loja).
- As cores de dentro da app (fundos, botões, destaques, imagens do Início e logótipo) seguem a cor do sistema, com as mesmas 7 cores do ícone: azul (por defeito), brow, claro, gray, green, red, rosa.
- Aviso "Mainuan Store atualizada" com botão **Reiniciar Loja Agora** depois de a loja se atualizar a si própria.
- `Protected: yes` no `DEBIAN/control`.

### Alterado
- O Início mostra 6 apps por categoria (as restantes só ao clicar na categoria).
- Atualização da própria loja: o `helper.py` instala com `dpkg -i` seguido de `apt-get install -f -y` (sem `apt-mark`), com verificação do pacote e do sha256 da release.
- A Mainuan Store nunca mostra o botão de desinstalar.

### Corrigido
- Capturas de ecrã da Mainuan Limpeza (lidas de `docs/screenshot.png` do repositório).

## [0.7.0] - 2026-11-26

### Adicionado
- 2 novas apps exclusivas Mainuan (total 10): **Mainuan Gerenciador Tarefas** (9.º) e **Mainuan Limpeza** (10.º).
- Banner "10 apps exclusivas Mainuan" (2.º banner, até 2027-08-30) com as 2 apps novas.
- Ícone da loja em 7 cores (azul por defeito, brow, claro, gray, green, red, rosa) que muda sozinho com a cor do sistema (KDE Plasma e GNOME). Pode forçar-se uma cor em `~/.config/mainuan-store/icon-color`.
- A própria Mainuan Store passa a atualizar-se pelas Atualizações da loja quando há uma nova release em github.com/mainuan/mainuan-store.
- Dependência nova: `libglib2.0-bin` (gdbus, para as notificações do sistema).

### Alterado
- A coluna "Ranking de Transferências" passa a **Recomendamos**.
- Ao abrir a loja, a cache é limpa e as atualizações são verificadas logo.
- No arranque do sistema, a verificação de atualizações é imediata (espera pela rede, se for preciso) e notifica na barra de notificações do sistema.
- Novo ícone azul (SVG + PNG 16/22/24/32/48; os PNG 64/128/256 foram removidos e o SVG escalável serve esses tamanhos).
- Versão das releases: a loja usa a tag (ex.: `v2.0`) como versão quando a tag é um número de versão.

### Corrigido
- A notificação de atualizações desaparece logo que as atualizações terminam.

## [0.6.3] - 2026-11-21

### Adicionado
- Banner temporário "8 apps exclusivas Mainuan" (`banners/00-apps-exclusivas-mainuan.jpg`), mostrado como 2.º banner, logo a seguir ao BEM-VINDO, de 2026-11-21 até 2027-08-30 (configurado em `banners/banners.json`).
- Pasta `/appimage` na raiz do disco, criada na instalação.

### Alterado
- As AppImages passam de `~/AppImages` para `/appimage`. As que já existiam são migradas automaticamente.
- `/appimage` fica protegida enquanto houver AppImages configuradas na loja: dono root e atributo imutável, sem permissões para o utilizador apagar ou alterar pastas ou ficheiros. Adicionar, atualizar e remover AppImages passa pelo helper (pkexec).
- Ao desinstalar a loja, a proteção é retirada e a pasta é devolvida ao utilizador.
- Novo ícone: azul da app (`#0399b2` → `#02829a`) e saco branco maior.
- Nova dependência: `e2fsprogs` (chattr).

### Corrigido
- Idioma pt-BR: sistemas em português do Brasil eram detetados como pt-PT. A deteção percorre agora todas as entradas de `LANGUAGE`, aceita `pt-BR`, e distingue a região quando só vem `pt`.

## 🆕 Nova Versão 0.6.2 (19 Novembro 2026)

Primeira versão publicada neste repositório. Vê as novidades no [CHANGELOG.md](CHANGELOG.md).

## Contribuição

Reporta problemas em [Issues](https://github.com/mainuan/mainuan-store/issues)
e envia alterações através de *pull request* para o ramo `main`. Todas as PR têm de passar
nas verificações de [CI](https://github.com/mainuan/mainuan-store/actions/workflows/ci.yml),
que têm de estar todas verdes (a passar). Regista qualquer alteração visível em
[CHANGELOG.md](CHANGELOG.md).
