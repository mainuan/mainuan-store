<div align="center">

<img src="pacote/usr/share/mainuan-store/assets/mainuan-store.svg" width="128" alt="Mainuan Store Icon"/>

# Mainuan Store

![Versão](https://img.shields.io/badge/versão-1.1.0-0fb5c4)
![Licença](https://img.shields.io/badge/licença-GPL--3.0--or--later-blue)
![Plataforma](https://img.shields.io/badge/plataforma-Linux-lightgrey)
![Idiomas](https://img.shields.io/badge/idiomas-PT%20%7C%20BR%20%7C%20EN%20%7C%20FR%20%7C%20ES-0fb5c4)

Loja de aplicações (centro de software) da distribuição **Mainuan**, feita em Python + PySide6/QML.
Instala e remove aplicações a partir de **APT**, **Flathub (Flatpak)**, **AppImage** e ficheiros **DEB**
locais, mostra as atualizações disponíveis e reúne as **12 apps exclusivas Mainuan**.

![Bem-vindo ao Mainuan Store](docs/banner-bem-vindo.jpg)

![12 apps exclusivas Mainuan](docs/banner-12-apps-exclusivas.jpg)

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

- **Início**: banner de boas-vindas com o beija-flor e o logótipo Mainuan, banners rotativos, categorias com as apps mais populares, colunas **Recomendamos**
  (apps exclusivas Mainuan) e **Em Destaque**.
- **Explorar**: catálogo completo por categoria (APT, Flatpak e AppImage).
- **Apps Mainuan**: menu próprio com as 12 apps exclusivas: logótipo, nome, versão, descrição,
  estado (instalada / não instalada) e botão **Instalar** ou **Remover**. Permite escolher várias apps
  e instalar ou remover todas de uma vez. Ao clicar numa app abre a janela completa com as capturas
  de ecrã e a descrição.
- **Instaladas**: lista das aplicações instaladas, com filtros por origem.
- **Atualizações**: APT, Flatpak, AppImage, firmware e apps Mainuan (releases GitHub). Depois de
  procurar, todas as atualizações vêm marcadas; desmarque as que não quiser instalar.
- **AppImage**: gestor integrado (pasta protegida `/appimage`).
- Instalação de ficheiros `.deb` e `.AppImage` com duplo clique.
- Interface em português (Portugal e Brasil), inglês, francês e espanhol, conforme o idioma do sistema.

## Apps exclusivas Mainuan

Cada app é instalada e atualizada a partir da **última release** do seu repositório GitHub
(ficheiro `.deb` anexado à release). Sempre que for publicada uma nova release, a loja mostra a
atualização em **Atualizações**.

| App | Repositório |
| --- | --- |
| Mainuan Kernel Installer | https://github.com/mainuan/mainuan-kernel-installer |
| Mainuan Otimizador | https://github.com/mainuan/mainuan-otimizador |
| Mainuan Webapp Manager | https://github.com/mainuan/mainuan-webapp-manager |
| Mainuan AppImage Manager | https://github.com/mainuan/mainuan-appimage-manager |
| Mainuan GRUB Editor | https://github.com/mainuan/mainuan-grub-editor |
| Mainuan Audio Player | https://github.com/mainuan/mainuan-audio-player |
| Mainuan Video Player | https://github.com/mainuan/mainuan-video-player |
| Mainuan Gerenciador Tarefas | https://github.com/mainuan/mainuan-gerenciador |
| Mainuan Limpeza | https://github.com/mainuan/mainuan-limpeza |
| Mainuan Aparência | https://github.com/mainuan/mainuan-aparencia |
| Mainuan Drivers | https://github.com/mainuan/mainuan-drivers |
| Mainuan APPS WIN | https://github.com/mainuan/mainuan-apps-win |

A lista está em `pacote/usr/share/mainuan-store/data/apps.json` (nome, pacote, repositório, ícone,
resumo, descrição e capturas de ecrã). Os ícones ficam em `assets/icons/` e as capturas em
`assets/screenshots/`. Em `debs/` podem ficar DEBs de reserva, usados só quando o repositório ainda
não tem nenhuma release.

## Avisos de atualizações

O serviço de utilizador `mainuan-store-updates.timer` procura atualizações do sistema (APT),
Flatpak, AppImage, firmware e apps Mainuan **1 minuto depois de iniciar a sessão** e depois **de 3 em
3 horas**. Se houver, mostra logo a notificação e um ícone na bandeja com o número de atualizações.
Quando as atualizações são instaladas (pela loja, Discover ou apt) o ícone desaparece logo.

## Campanhas de wallpapers

A loja pode mudar o wallpaper do ambiente de trabalho durante um período (ex.: Natal), sem menu
nem opções. Cada campanha é uma pasta em `pacote/usr/share/mainuan-store/wallpapers/<id>/`:

```
wallpapers/natal-2026/
├── campanha.json
├── Mainuan-Natal-Arvore-4K-pt-PT.jpg
├── Mainuan-Natal-Arvore-4K-pt-BR.jpg
├── Mainuan-Natal-Arvore-4K-en.jpg
├── Mainuan-Natal-Arvore-4K-fr.jpg
└── Mainuan-Natal-Arvore-4K-es.jpg
```

```json
{
  "id": "natal-2026",
  "nome": {"pt_PT": "Mainuan Natal 2026", "en": "Mainuan Christmas 2026"},
  "inicio": null,
  "fim": "2027-01-06T23:59:59",
  "wallpapers": {"pt_PT": "Mainuan-Natal-Arvore-4K-pt-PT.jpg", "pt_BR": "…", "en": "…", "fr": "…", "es": "…"},
  "idioma_por_defeito": "en"
}
```

- `inicio`: `null` = começa logo que o utilizador atualiza a loja; ou uma data (`"2027-03-01T00:00:00"`).
- `fim`: data e hora (hora do computador) em que termina.
- O wallpaper escolhido segue o idioma do sistema (pt-PT, pt-BR, inglês, francês, espanhol); os
  outros idiomas usam o inglês.
- Só muda o fundo do ambiente de trabalho (não o ecrã de bloqueio), em todos os ecrãs.
- Antes de aplicar, guarda o wallpaper de cada ambiente de trabalho; quando a campanha termina repõe-o
  (do tema, do layout ou escolhido pelo utilizador). Se o utilizador mudou o wallpaper durante a
  campanha, a escolha dele fica.
- Os wallpapers aparecem também na secção de wallpapers do sistema (`/usr/share/wallpapers/Mainuan-…`).
- Quem aplica e repõe é o serviço de utilizador `mainuan-store-wallpaper.timer` (30 s depois de entrar
  na sessão, de hora a hora e à meia-noite) e logo a seguir à instalação/atualização da loja.
- O `build.sh` deixa de fora as campanhas que já terminaram: os wallpapers saem na atualização seguinte.

## Palavra-passe de administrador

- **Instalar, remover e atualizar** aplicações (APT, Flatpak e DEB) pede sempre a palavra-passe de
  administrador (`pkexec`, programa `helper-auth.py`).
- Se escolher **várias apps de uma vez** (ou atualizar várias), a palavra-passe é pedida **uma só vez**
  para o lote inteiro.
- As tarefas de fundo (atualizar as listas do APT, escolher o repositório mais rápido, pasta
  `/appimage`, firmware e fontes) usam `helper.py` e não pedem palavra-passe aos administradores
  (regra polkit `etc/polkit-1/rules.d/49-mainuan-store.rules`). Este helper não instala nem remove nada.

## Estrutura do projeto

```
mainuan-store/
├── README.md
├── CHANGELOG.md
├── RELEASE.md            notas da release atual (texto para o GitHub)
├── LICENSE               GPL-3.0
├── build.sh              gera o ficheiro DEB em release/
├── docs/                 banner e capturas de ecrã
├── release/
│   └── mainuan-store_1.0.0_all.deb
└── pacote/               árvore do pacote DEB
    ├── DEBIAN/           control, postinst, postrm
    ├── etc/polkit-1/rules.d/
    └── usr/
        ├── bin/                         mainuan-store, mainuan-store-tray
        ├── lib/systemd/user/            serviço/temporizador de avisos de atualizações
        └── share/mainuan-store/
            ├── main.py, backend.py, helper.py, helper-auth.py, rootd.py, strings.py, ...
            ├── qml/                     interface (Main.qml e componentes)
            ├── data/                    apps.json, catalog.json, destaque.json
            ├── assets/                  ícones, capturas, logótipos
            ├── banners/                 banners do Início (ver LEIA-ME.txt)
            └── debs/                    DEBs de reserva (opcional)
```
## Requisitos

- Distribuição baseada em **Debian/Ubuntu** (APT e `dpkg`) com **polkit** (`pkexec`)
- Python 3.10 ou superior
- PySide6 (`python3-pyside6.*`), `python3-dbus`, `libqt6svg6` e os módulos QML do Qt 6 (Quick, Controls, Layouts, Window e Dialogs)
- Recomendados: `flatpak`, `fwupd`, `python3-yaml`, `libfuse2t64` (ou `libfuse2`) e `desktop-file-utils`

## Instalar

```bash
sudo apt install ./release/mainuan-store_1.1.0_all.deb
```
## Banners de publicidade

Para mostrar um banner no Início basta colocar a imagem (1920 × 384 px, JPG, PNG ou WEBP) em `usr/share/mainuan-store/banners/`, compilar o pacote e atualizar a app. Vê as instruções completas em [`LEIA-ME.txt`](usr/share/mainuan-store/banners/LEIA-ME.txt).

## Aviso de atualizações

O `mainuan-store-updates.timer` (unidade de utilizador do systemd, ligada a `graphical-session.target`) corre `mainuan-store-tray` 5 minutos após o início da sessão e depois a cada 3 horas. Sem atualizações, termina de imediato; com atualizações, mostra a notificação e o ícone na bandeja até ficarem instaladas. Para o desligar, desmarca o aviso nas Definições da loja (ou `systemctl --user mask mainuan-store-updates.timer`).

## Licença

Distribuído sob a licença **GPL-3.0 ou posterior**. Vê o ficheiro [LICENSE](LICENSE).

## Autor

**David Caixinha** — tugatechlabDC

## [1.1.0] - 2026-12-19

### Adicionado
- **Campanhas de wallpapers** (sem menu nem opções): pasta `wallpapers/<campanha>/` com um
  `campanha.json` e um wallpaper por idioma. Ao atualizar a loja, os wallpapers entram na secção de
  wallpapers do sistema e o fundo do ambiente de trabalho muda logo para o do idioma do sistema
  (pt-PT, pt-BR, inglês, francês, espanhol; outros idiomas usam o inglês). O ecrã de bloqueio não muda.
  Quando a campanha termina, volta o wallpaper que o utilizador tinha (do tema ou do layout).
- **Campanha de Natal 2026**: wallpaper «Mainuan Natal Árvore 4K» em 5 idiomas, até 06/01/2027 às 23:59.
- Serviço de utilizador `mainuan-store-wallpaper` (30 s após o início de sessão, de hora a hora e à
  meia-noite) e aplicação imediata após instalar/atualizar a loja.
- `ferramentas/campanhas.py`: o `build.sh` retira do pacote as campanhas já terminadas.

### Alterado
- **Avisos de atualizações**: a primeira verificação é feita **1 minuto** depois de iniciar a sessão e
  depois **de 3 em 3 horas** (sem atraso aleatório). As listas são sempre atualizadas antes de
  verificar, para apanhar atualizações novas do sistema e das apps; a notificação e o ícone na bandeja
  aparecem logo a seguir.
- O ícone da bandeja desaparece logo que as atualizações são instaladas, também quando são instaladas
  por outro programa (Discover, apt).

## [1.0.0] - 2026-12-16

Primeira versão estável.

### Alterado
- **Banner de boas-vindas do Início** («Bem-vindo ao Mainuan Store»): o fundo tem agora um
  **beija-flor** a voar em direção ao logótipo Mainuan, com brilho e contorno na cor do tema. O texto e o
  logótipo Mainuan mantêm-se iguais. Aplicado a todas as cores de destaque (azul, castanho, claro,
  cinzento, verde, vermelho e rosa).
- **Mainuan Otimizador**: novas capturas de ecrã (Resumo com o menu recolhido e expandido).
- **Mainuan Limpeza**: novas capturas de ecrã (Resumo com o menu expandido e recolhido), incluídas na
  loja em vez de serem descarregadas do repositório.

## [0.11.0] - 2026-12-15

### Adicionado
- Novo menu **Apps Mainuan** (entre Explorar e Instaladas) com o título **Aplicações Mainuan**, o
  logótipo Mainuan e um banner próprio. Mostra as 12 apps exclusivas com logótipo, nome, versão,
  tamanho, descrição curta, estado (instalada / não instalada) e botão **Instalar** ou **Remover**.
  Ao clicar numa app abre a janela completa com as capturas de ecrã e a descrição.
- Seleção de várias apps no menu Apps Mainuan para **instalar ou remover todas de uma vez**.
- Três novas apps exclusivas em **Recomendamos** e em Apps Mainuan, atualizadas a partir das releases
  GitHub de cada uma:
  - **Mainuan Aparência**: https://github.com/mainuan/mainuan-aparencia
  - **Mainuan Drivers**: https://github.com/mainuan/mainuan-drivers
  - **Mainuan APPS WIN**: https://github.com/mainuan/mainuan-apps-win
- DEBs de reserva destas três apps (Aparência 2.0.0, Drivers 1.1.1, APPS WIN 1.7.0), usados só enquanto
  o repositório GitHub ainda não tiver nenhuma release.

### Alterado
- **Mainuan GRUB Editor**: novo ícone, nova captura de ecrã e nova descrição; repositório
  https://github.com/mainuan/mainuan-grub-editor (continua a atualizar-se a cada nova release).
- Segundo banner do Início: agora mostra as **12 apps exclusivas Mainuan**.
- Colunas **Recomendamos** e **Em Destaque** mais largas (mesma largura) para os nomes das apps
  aparecerem completos.
- **Atualizações**: depois de procurar, todas as atualizações vêm marcadas por defeito; o utilizador
  desmarca as que não quiser instalar.
- **Palavra-passe de administrador** volta a ser pedida para instalar, remover e atualizar aplicações
  (APT, Flatpak e DEB). Quando são escolhidas várias apps de uma vez, a palavra-passe é pedida uma só
  vez para o lote inteiro. Se o pedido for cancelado, as restantes apps desse lote não voltam a perguntar.
- As operações de instalar/remover/atualizar entram numa fila e são feitas uma de cada vez (o APT não
  permite duas ao mesmo tempo).
- Atualizações Flatpak de apps instaladas para todo o sistema passam também pela palavra-passe.

### Removido
- As apps exclusivas Mainuan deixaram de aparecer no menu **Explorar** (têm agora o menu Apps Mainuan).

### Segurança
- O helper sem palavra-passe (`helper.py`) já não aceita instalar, remover nem atualizar pacotes;
  só o novo `helper-auth.py` (fora da regra polkit) o faz.

### Corrigido
- Erro interno quando o pedido de palavra-passe era cancelado logo ao abrir a sessão de administrador.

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
