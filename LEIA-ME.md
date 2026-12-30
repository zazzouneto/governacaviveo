# Portal de Governança no GitHub Pages com acesso por token

## Como a proteção funciona

O GitHub Pages só entrega arquivos estáticos: ele não tem servidor para checar senha. Por isso o portal **não é escondido por uma tela de login**. Ele é **criptografado**:

- O `docs/index.html` publicado contém só a tela de acesso e o portal criptografado (AES-256-GCM). Nomes, cards e dados não aparecem legíveis nem no código-fonte.
- A chave vem do token (PBKDF2-SHA256 com 600.000 iterações). Sem o token, o conteúdo não pode ser lido.
- A abertura acontece no navegador de quem acessa. O token nunca é enviado para nenhum servidor.
- "Manter acesso até fechar o navegador" guarda o token só naquela aba (sessionStorage). Ao fechar o navegador, o token é pedido de novo.

## Passo a passo da publicação

1. **Crie o repositório** na organização do GitHub (ex.: `governanca-demandas`). Se o plano permitir, deixe-o **privado**.
2. **Suba só a pasta `docs/`** com o `index.html` protegido.
   ⚠️ **Nunca faça commit do HTML original** (`portal-governanca-original.html`), nem em outra pasta ou branch. Ele fica no histórico do Git para sempre.
3. Em **Settings → Pages**, escolha **Deploy from a branch**, branch `main`, pasta `/docs`, e salve.
4. Em poucos minutos o endereço aparece na própria tela de Pages (ex.: `https://<org>.github.io/governanca-demandas/`).
5. **Envie o token por um canal separado do link** (ex.: link no convite e token por chat individual do Teams). Nunca coloque o token no repositório, no README ou no convite da reunião.

## Como atualizar o portal

Sempre que o portal mudar:

```bash
pip install cryptography
python3 proteger.py portal-governanca-original.html docs/index.html --token SEU-TOKEN-ATUAL
git add docs/index.html && git commit -m "Atualiza portal" && git push
```

## Como trocar o token (rotação)

Troque o token quando alguém sair do grupo de acesso, quando houver suspeita de vazamento e, de rotina, a cada trimestre:

```bash
python3 proteger.py portal-governanca-original.html docs/index.html   # sem --token gera um novo
```

Publique e distribua o token novo. O antigo deixa de funcionar na hora.

## Cockpit da Coordenação de Produto (`cockpit/`)

Página à parte, com senha própria, para a gestão da Coordenação de Produto: torres, roadmap de features, laboratório de ideias, backlog, capacidade, decisões, riscos, escalonamentos e pendências.

- **Endereço:** `https://zazzouneto.github.io/governacaviveo/cockpit/`
- **Proteção:** igual à do portal (AES-256-GCM, PBKDF2-SHA256 com 600.000 iterações), mas com senha separada. O conteúdo e os dados ficam criptografados dentro do próprio `cockpit/index.html`.
- **Vídeo do Iagilizador:** usa o `Iagiliza (1).mp4` da raiz. O vídeo **não é criptografado**; quem tiver o link do arquivo consegue abri-lo.
- **Como atualizar:** as alterações ficam salvas no navegador. No cockpit, clique em **Exportar para o Git**, substitua o `cockpit/index.html` por esse arquivo e faça o commit.
- **Senha:** nunca grave a senha no repositório. Troque em *Configurações → Trocar senha* e depois exporte e faça o commit.
- **Importação do Azure DevOps:** em *Backlog → Importar CSV*, a torre de cada item é reconhecida pela Area Path.

## Limites desta solução (para o gestor)

- **Token compartilhado:** todos usam o mesmo token, então não há registro de quem acessou. Para acesso individual e rastreável, use uma das opções abaixo.
- **Quem já abriu viu o conteúdo:** trocar o token protege as versões novas, mas não "desfaz" o que já foi visto ou baixado.
- **Força do token:** o gerado tem cerca de 98 bits aleatórios, o que torna inviável descobrir por tentativa. Não troque por uma senha curta ou fácil.

## Alternativas com login corporativo (mais fortes)

| Opção | Como funciona | Quando usar |
|---|---|---|
| **GitHub Pages privado** (GitHub Enterprise Cloud) | O site só abre para quem tem acesso de leitura ao repositório, com login no GitHub | Se a Viveo já usa GitHub Enterprise Cloud |
| **Azure Static Web Apps + Microsoft Entra ID** | Login com a conta Microsoft da Viveo (SSO), com restrição ao tenant da empresa | Se o time já usa Azure, a opção mais alinhada a um ambiente corporativo |

Nas duas, o portal pode ser publicado **sem criptografia**, porque o próprio serviço bloqueia quem não está autorizado.
