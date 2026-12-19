# Changelog

Todas as alterações relevantes da Mainuan Store.

O formato segue o [Keep a Changelog](https://keepachangelog.com/pt-PT/1.1.0/).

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


## 🎉 Lançamento inicial --> [0.6.2] - 2026-11-19

### Estado da versão
- Instalação, atualização e remoção de aplicações a partir de APT, Flathub (Flatpak), AppImage e ficheiros DEB locais.
- Início com banner de boas-vindas, banners rotativos, aplicações exclusivas Mainuan e Ranking de Transferências.
- Explorar com catálogo de 42 aplicações em 13 categorias e pesquisa em APT, Flatpak e AppImage.
- Atualizações de APT, Flatpak, AppImage e firmware (LVFS, com `fwupd`), com aviso na área de notificações.
- Gestão de AppImage: instalar por ficheiro ou arrastando para a janela, integração no menu e atualização por URL (GitHub, GitLab, Codeberg ou ligação direta).
- Definições: fonte padrão, repositórios APT e Flatpak, atualizações de firmware e avisos de atualizações.
- Menu lateral reduzido ou expandido, com a escolha guardada.
- Operações de administrador através de polkit (`pkexec`) com um programa auxiliar que só aceita comandos permitidos.
- Interface em português (PT), português (BR), inglês, francês e espanhol.

## Author

Desenvolvido e mantido por David Caixinha

## Contribute

Para reportar erros ou pedir funcionalidades:
- **Issues**: https://github.com/mainuan/mainuan-store/issues
- **Discussions**: https://github.com/mainuan/mainuan-store/discussions
- **Email**: info@mainuanlinux.com
