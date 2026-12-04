# 🎬 Meu Streaming

Plataforma de streaming **local e pessoal** para um único vídeo MP4. Um servidor feito apenas com a biblioteca padrão do Python guarda o vídeo no seu computador, registra as informações em um banco **SQLite** e entrega uma interface web em tons de roxo, lilás e lavanda para assistir, editar, substituir e excluir o vídeo.

---

## Sumário

- [Objetivo do projeto](#objetivo-do-projeto)
- [Funcionalidades](#funcionalidades)
- [Tecnologias utilizadas](#tecnologias-utilizadas)
- [Estrutura de arquivos e pastas](#estrutura-de-arquivos-e-pastas)
- [Requisitos](#requisitos)
- [Instalação e execução](#instalação-e-execução)
- [Acesso pelo navegador](#acesso-pelo-navegador)
- [Como usar](#como-usar)
- [Banco de dados SQLite](#banco-de-dados-sqlite)
- [Armazenamento dos vídeos e arquivos temporários](#armazenamento-dos-vídeos-e-arquivos-temporários)
- [Reprodução e suporte a HTTP Range](#reprodução-e-suporte-a-http-range)
- [Rotas do servidor](#rotas-do-servidor)
- [Interface visual](#interface-visual)
- [Segurança e validações implementadas](#segurança-e-validações-implementadas)
- [Observações sobre o funcionamento local](#observações-sobre-o-funcionamento-local)
- [Limitações conhecidas](#limitações-conhecidas)
- [Problemas comuns](#problemas-comuns)

---

## Objetivo do projeto

O **Meu Streaming** permite cadastrar **um vídeo MP4 por vez**, guardá-lo no computador e assistir a ele diretamente no navegador, com a sensação de uma pequena plataforma de streaming. O projeto também é um bom exemplo de estudo, pois reúne em poucos arquivos:

- um servidor HTTP escrito em Python puro;
- recebimento de arquivos grandes por formulário, sem carregar o vídeo inteiro na memória;
- persistência de dados com SQLite;
- entrega de vídeo em pedaços (HTTP Range), permitindo avançar e retroceder sem baixar tudo de novo;
- uma interface HTML com CSS incorporado.

---

## Funcionalidades

| Funcionalidade | Como funciona |
|---|---|
| Adicionar vídeo MP4 | Formulário com nome, descrição e arquivo. Se o nome ficar em branco, é usado o nome do arquivo. |
| Reproduzir no navegador | Player nativo do navegador (`<video controls>`) com play/pausa, barra de progresso, volume e tela cheia. |
| Avançar e retroceder | Pela barra de progresso (suportada pelo HTTP Range). As setas ← e → do teclado também funcionam com o player selecionado. |
| Editar nome e descrição | Formulário próprio, com validação de tamanho. |
| Substituir o vídeo | O arquivo antigo só é apagado depois que o novo foi recebido, validado e salvo. |
| Excluir o vídeo | Pede confirmação na própria página e remove o registro do banco e o arquivo do disco. |
| Informações do vídeo | Nome, arquivo enviado, formato, tamanho, data de cadastro e situação do arquivo. |
| Situação do arquivo | Indica `Disponível`, `Arquivo não encontrado no disco` ou `Tamanho do arquivo diferente do cadastrado`. |
| Mensagens de sucesso e erro | Avisos coloridos exibidos no topo da página após cada operação. |
| Interface responsiva | Layout adaptado para computador e celular. |

> **Apenas um vídeo por vez.** Se já houver um vídeo cadastrado, é preciso usar **Substituir vídeo** ou excluir o atual antes de adicionar outro.

---

## Tecnologias utilizadas

| Tecnologia | Uso no projeto |
|---|---|
| **Python 3** | Servidor HTTP (`http.server`), regras de negócio, validações e acesso ao banco. |
| **SQLite** (módulo `sqlite3`) | Banco de dados criado automaticamente. |
| **HTML5** | Estrutura da interface, formulários e player de vídeo. |
| **CSS** (dentro da tag `<style>`) | Toda a aparência visual, incorporada ao `index.html`. |
| **SVG embutido** | Ícones e favicon, sem arquivos de imagem externos. |

O projeto **não usa** JavaScript, frameworks, bibliotecas de terceiros, CSS em arquivo separado nem fontes ou imagens baixadas da internet.

Módulos da biblioteca padrão utilizados: `html`, `os`, `re`, `shutil`, `socket`, `sqlite3`, `sys`, `tempfile`, `threading`, `traceback`, `uuid`, `contextlib`, `datetime`, `email.utils`, `http.server` e `urllib.parse`.

---

## Estrutura de arquivos e pastas

```text
Meu-Streaming/
├── meu_streaming.py      # Servidor Python + banco SQLite
├── index.html            # Interface (HTML + CSS incorporado)
├── README.md             # Esta documentação
└── dados/                # Criada automaticamente na primeira execução
    ├── meu_streaming.db  # Banco de dados SQLite
    ├── videos/           # Vídeo cadastrado
    └── tmp/              # Envios em andamento (arquivos .part)
```

| Item | Descrição |
|---|---|
| `meu_streaming.py` | Único código Python. Cria as pastas e o banco, recebe os envios, valida o MP4, entrega o vídeo e renderiza a página. |
| `index.html` | Modelo da página. O Python o lê, mostra ou oculta blocos e troca os marcadores `{{CHAVE}}` pelos dados reais. |
| `dados/` | Criada ao lado de `meu_streaming.py`. Contém tudo o que o programa grava. |

> **Sobre o `style.css`:** caso exista um arquivo `style.css` na pasta (versão antiga do projeto), ele **não é usado**. O `index.html` não o referencia e o servidor não possui rota para entregá-lo. Todo o estilo atual está dentro da tag `<style>` do `index.html`.

> O `index.html` e o `meu_streaming.py` precisam ficar **na mesma pasta**. Se o `index.html` não for encontrado, o programa informa o erro e encerra.

---

## Requisitos

- **Python 3.7 ou superior** (necessário para `ThreadingHTTPServer`). O projeto foi desenvolvido e testado com Python 3.12.
- Um navegador moderno.
- Espaço livre em disco suficiente para o vídeo.

**Não é necessário instalar nenhuma biblioteca.** Não existe `requirements.txt` porque o projeto usa somente a biblioteca padrão do Python.

---

## Instalação e execução

### 1. Organize os arquivos

Coloque `meu_streaming.py` e `index.html` na mesma pasta, por exemplo `Meu-Streaming`.

### 2. Abra um terminal na pasta do projeto

No VS Code, use **Terminal → New Terminal**. Confirme que o terminal está na pasta que contém o `meu_streaming.py`.

### 3. Execute o servidor

```bash
python meu_streaming.py
```

Dependendo do sistema, o comando pode ser `python3 meu_streaming.py` (Linux/macOS) ou `py meu_streaming.py` (Windows).

### 4. Confirme a mensagem no terminal

```text
Meu Streaming rodando em http://127.0.0.1:8000  (Ctrl+C para encerrar)
Dados em: <caminho da pasta>/dados
```

### 5. Encerrar

Pressione `Ctrl+C` no terminal.

### Configurações opcionais (variáveis de ambiente)

| Variável | Padrão | Função |
|---|---|---|
| `MEU_STREAMING_HOST` | `127.0.0.1` | Endereço em que o servidor escuta. |
| `MEU_STREAMING_PORT` | `8000` | Porta do servidor. |
| `MEU_STREAMING_MAX_MB` | `10240` | Tamanho máximo do vídeo, em MB (10 GB). |

Exemplo, trocando a porta:

```bash
# Linux / macOS
MEU_STREAMING_PORT=8080 python3 meu_streaming.py
```

```powershell
# Windows (PowerShell)
$env:MEU_STREAMING_PORT=8080; python meu_streaming.py
```

---

## Acesso pelo navegador

Com o servidor em execução, abra:

```text
http://127.0.0.1:8000
```

> ⚠️ **Não abra o `index.html` com duplo clique nem com `file:///`.** O `index.html` é um modelo preenchido pelo Python e seus formulários enviam dados para rotas do servidor (como `/adicionar`). Abrindo o arquivo diretamente, o navegador mostra o erro `ERR_FILE_NOT_FOUND`. Sempre acesse pelo endereço `http://127.0.0.1:8000`.

---

## Como usar

### Adicionar o primeiro vídeo

1. Com nenhum vídeo cadastrado, a página mostra a tela inicial com o formulário.
2. Preencha o **nome** (opcional) e a **descrição** (opcional).
3. Escolha o arquivo `.mp4` em **Arquivo MP4**.
4. Clique em **Adicionar vídeo** e aguarde a página recarregar. Em arquivos grandes, o envio leva um tempo e não há barra de progresso.

### Assistir

Depois do cadastro, o player aparece no topo da página. Use os controles nativos para pausar, continuar, navegar pela barra de progresso, ajustar o volume e ativar a tela cheia.

### Editar nome e descrição

No cartão **Editar detalhes**, altere os campos e clique em **Salvar alterações**.

### Substituir o vídeo

No cartão **Substituir vídeo**, escolha o novo MP4 e envie. O vídeo antigo só é removido depois que o novo for salvo com sucesso. Se o novo arquivo for inválido, o vídeo atual permanece intacto.

### Excluir o vídeo

No cartão **Excluir vídeo**, clique em **Excluir vídeo**, depois em **Sim, excluir**. Para desistir, clique em **Cancelar**. A exclusão remove o registro do banco e o arquivo do disco.

---

## Banco de dados SQLite

O banco é o arquivo `dados/meu_streaming.db`, criado automaticamente na primeira execução, junto com a tabela `videos`. Os dados continuam salvos depois que o programa é fechado e aberto novamente.

### Tabela `videos`

| Coluna | Tipo | Regras |
|---|---|---|
| `id` | `INTEGER` | Chave primária, com `CHECK (id = 1)`. |
| `nome` | `TEXT` | Obrigatório, de 1 a 120 caracteres. |
| `descricao` | `TEXT` | Obrigatório, padrão vazio (limite de 2000 caracteres validado pelo programa). |
| `data_cadastro` | `TEXT` | Data e hora no formato ISO, exibida como `dd/mm/aaaa às HH:MM`. |
| `arquivo` | `TEXT` | Nome do arquivo salvo em `dados/videos/`. Único. |
| `nome_original` | `TEXT` | Nome do arquivo como foi enviado. |
| `tamanho` | `INTEGER` | Tamanho em bytes, maior que zero. |
| `formato` | `TEXT` | Padrão `mp4`. |

### Como o banco é usado

- **Apenas um registro:** o `id` fixo em `1` com `CHECK` garante, no próprio banco, que existe no máximo um vídeo.
- **Consultas parametrizadas:** os valores são enviados com `?`, nunca concatenados no SQL.
- **Transações:** as gravações usam `BEGIN IMMEDIATE`, com `COMMIT` em caso de sucesso e `ROLLBACK` em caso de erro.
- **Trava de operações:** um `threading.Lock` impede que cadastro, substituição, edição e exclusão aconteçam ao mesmo tempo.
- **Coerência entre banco e arquivo:** se a gravação no banco falhar, o arquivo recém-salvo é removido.

---

## Armazenamento dos vídeos e arquivos temporários

Tudo fica na pasta `dados/`, criada ao lado do `meu_streaming.py`.

| Local | Conteúdo |
|---|---|
| `dados/videos/` | O vídeo cadastrado, salvo com um nome aleatório (`<32 caracteres hexadecimais>.mp4`). O nome original fica registrado no banco. |
| `dados/tmp/` | Envios em andamento, gravados como arquivos `.part`. |

### Fluxo de um envio

1. O arquivo é recebido **em blocos de 1 MB** e gravado direto em `dados/tmp/`, sem carregar o vídeo inteiro na memória.
2. Ao terminar, os dados são forçados para o disco (`fsync`).
3. O programa valida a extensão e a estrutura do MP4.
4. Se tudo estiver certo, o arquivo é movido para `dados/videos/` com `os.replace` (troca atômica no mesmo disco) e o banco é atualizado.
5. Em caso de qualquer falha, o arquivo temporário é apagado e nada muda.

### Limpeza automática

Sempre que o servidor inicia, ele remove os arquivos `.part` sobrando em `dados/tmp/` e os arquivos de `dados/videos/` que não pertencem ao registro do banco (sobras de envios interrompidos). Se algum arquivo não puder ser removido na hora, o programa registra um aviso no terminal e tenta de novo na próxima inicialização.

---

## Reprodução e suporte a HTTP Range

O vídeo é entregue pela rota `/video`, em blocos de 256 KB, sem carregar o arquivo na memória. O servidor implementa:

- respostas `200` (arquivo inteiro) e `206` (trecho do arquivo);
- cabeçalhos `Accept-Ranges`, `Content-Range` e `Content-Length`;
- resposta `416` quando o trecho pedido está fora do arquivo;
- requisições `HEAD`;
- `ETag`, `Last-Modified`, `If-Range` e `If-None-Match` (resposta `304`);
- pedidos com várias faixas recebem o arquivo inteiro (`200`), o que a especificação HTTP permite.

Graças ao Range, o navegador consegue pular para qualquer ponto do vídeo sem baixar tudo desde o início.

---

## Rotas do servidor

| Método | Rota | Função |
|---|---|---|
| `GET` / `HEAD` | `/` e `/index.html` | Página principal. Aceita `?m=` (mensagem de sucesso) e `?e=` (mensagem de erro). |
| `GET` / `HEAD` | `/video` | Entrega do vídeo, com suporte a Range. |
| `POST` | `/adicionar` | Cadastra o vídeo (formulário `multipart/form-data`). |
| `POST` | `/substituir` | Substitui o vídeo (formulário `multipart/form-data`). |
| `POST` | `/editar` | Altera nome e descrição. |
| `POST` | `/excluir` | Exclui o vídeo (exige confirmação). |

Após cada `POST`, o servidor responde com um redirecionamento (`303`) de volta para `/`, levando o código da mensagem a exibir. Qualquer outra rota responde `404`.

---

## Interface visual

A interface usa uma identidade **roxa**, com variações de **lilás** e **lavanda**, fundo suave e cartões claros. Todo o CSS está dentro do `index.html`.

### Paleta de cores

| Cor | Código | Uso |
|---|---|---|
| Roxo escuro | `#241438` | Texto principal e cabeçalho. |
| Roxo principal | `#7138B8` | Botões e destaques. |
| Roxo vibrante | `#914FE0` | Degradês e foco dos campos. |
| Lilás | `#B78AEF` | Detalhes, bordas e ícones. |
| Lavanda clara | `#E9DDF8` | Selos, ícones e botões suaves. |
| Fundo | `#F7F3FC` | Fundo da página. |
| Cartões | `#FFFEFF` | Branco suave dos cartões. |

Verde (`#2E7D5B`) e rosa-avermelhado (`#B3265F`) são usados somente nas mensagens de sucesso e de erro.

### Características

- Cabeçalho em degradê roxo com a marca e um selo que mostra a situação do vídeo.
- Fundo com gradientes suaves em tons de lavanda.
- Cartões com bordas arredondadas e sombras discretas.
- Botões arredondados em formato de pílula, com degradê e efeito suave ao passar o mouse.
- Campos de formulário modernos e área de seleção de arquivo com borda tracejada.
- Player integrado ao design, com moldura arredondada.
- Ícones em SVG embutido e favicon incorporado.
- Fonte do sistema (`Segoe UI`, `Trebuchet MS`, `system-ui` e outras), sem baixar fontes da internet.
- Layout responsivo, com ajustes para telas de até 820 px e 560 px.
- Respeita a preferência do sistema por menos animações (`prefers-reduced-motion`).

### Como o `index.html` funciona

O `index.html` é um modelo com dois tipos de marcação, interpretados pelo Python:

- **Blocos condicionais** entre marcadores de comentário HTML (como `SE:video`, `SE:vazio`, `SE:disponivel`, `SE:indisponivel`, `SE:ok` e `SE:erro`), que são mantidos ou removidos conforme o estado do sistema.
- **Marcadores `{{CHAVE}}`**, como `{{NOME}}` e `{{TAMANHO}}`, substituídos pelos dados reais, já com os caracteres especiais do HTML escapados.

---

## Segurança e validações implementadas

Tudo o que está listado abaixo existe no código.

### Validação do arquivo enviado

- A extensão precisa ser `.mp4` (sem diferenciar maiúsculas e minúsculas).
- O conteúdo é verificado: o arquivo precisa começar com a caixa `ftyp`, conter `moov` e conter dados (`mdat` ou `moof`). Arquivos truncados ou que não são MP4 de verdade são recusados, mesmo com extensão `.mp4`.
- O tamanho máximo é de 10 GB por padrão, verificado antes e durante o envio.
- O espaço livre em disco precisa ser maior que o tamanho do envio somado a uma reserva de 64 MB.
- Só é aceito um arquivo por envio, e o campo do formulário precisa se chamar `arquivo`.

### Tratamento de nomes e textos

- O vídeo é salvo com nome aleatório (UUID). O nome enviado pelo usuário nunca é usado como caminho no disco.
- Do nome enviado, só é guardado o último trecho (sem pastas), limitado a 255 caracteres e sem caracteres de controle.
- O caminho do vídeo só é aceito se o nome guardado no banco seguir exatamente o padrão esperado.
- Nome: de 1 a 120 caracteres. Descrição: até 2000 caracteres.
- Caracteres de controle são removidos dos textos.
- Todo texto exibido na página passa por `html.escape`, o que impede a injeção de HTML.

### Proteções do servidor

- Por padrão, o servidor escuta somente em `127.0.0.1` (apenas o próprio computador acessa).
- Com o servidor em endereço local, o cabeçalho `Host` é verificado, o que protege contra ataques de DNS rebinding.
- Nos `POST`, os cabeçalhos `Origin` ou `Referer`, quando presentes, precisam apontar para o mesmo servidor, o que bloqueia formulários enviados por outros sites.
- A exclusão exige o campo de confirmação do formulário.
- Cabeçalho `Content-Security-Policy` restritivo (`default-src 'none'`, `form-action 'self'`, `frame-ancestors 'none'` e outros) e `X-Content-Type-Options: nosniff`.
- Corpo de formulários comuns limitado a 100 000 bytes e campos de texto do envio limitados a 64 KB.
- Páginas com `Cache-Control: no-store` e vídeo com `no-cache`.

### Integridade dos dados

- Consultas SQL parametrizadas e transações com `ROLLBACK` em caso de erro.
- Na substituição, o novo arquivo é salvo e registrado antes de o antigo ser apagado.
- Se houver falha ao gravar no banco, o arquivo novo é removido.
- Erros inesperados são registrados no terminal e o usuário recebe uma mensagem amigável, sem detalhes internos.

---

## Observações sobre o funcionamento local

- O projeto foi feito para uso **pessoal e local**. Os dados nunca saem do seu computador.
- **Não há login, senha nem HTTPS.** Se você alterar `MEU_STREAMING_HOST` para expor o servidor na rede, qualquer pessoa que alcançar o endereço poderá ver, substituir ou excluir o vídeo, e a verificação do cabeçalho `Host` deixa de ser aplicada.
- Para fazer **backup**, copie a pasta `dados/` com o servidor parado.
- Para **reiniciar do zero**, pare o servidor e apague a pasta `dados/`. Ela será recriada na próxima execução.
- O servidor atende vários acessos ao mesmo tempo (uma thread por conexão).

---

## Limitações conhecidas

- **Um único vídeo** cadastrado por vez.
- O player é o **player nativo do navegador**. Os botões de avançar e retroceder 10 segundos não existem, pois o projeto não usa JavaScript. A navegação é feita pela barra de progresso ou pelas setas do teclado.
- O envio é um formulário comum: **não há barra de progresso**, e a página só recarrega ao final.
- A reprodução depende dos formatos de áudio e vídeo que o navegador suporta dentro do MP4.
- No Windows, excluir ou substituir o vídeo enquanto ele está sendo reproduzido pode impedir a remoção imediata do arquivo antigo. Nesse caso o registro é atualizado normalmente, um aviso aparece no terminal e o arquivo sobrando é apagado na próxima inicialização.

---

## Problemas comuns

| Problema | Causa provável | Solução |
|---|---|---|
| `Failed to Load Page` / `ERR_FILE_NOT_FOUND` com `file:///adicionar` | O `index.html` foi aberto direto, sem o servidor. | Rode `python meu_streaming.py` e acesse `http://127.0.0.1:8000`. |
| `can't open file ... No such file or directory` | O terminal está numa pasta que não contém o `meu_streaming.py`. | Entre na pasta certa com `cd` ou rode o comando com o caminho completo do arquivo. |
| `index.html não encontrado` | O `index.html` não está na mesma pasta do `.py`. | Coloque os dois arquivos juntos. |
| `ERRO ao abrir 127.0.0.1:8000` | A porta 8000 já está em uso. | Defina outra porta com `MEU_STREAMING_PORT`. |
| "O arquivo não é um MP4 válido" | O arquivo está corrompido, incompleto ou não é um MP4 de verdade. | Reexporte ou baixe o vídeo novamente. |
| Vídeo cadastrado, mas o player não toca | O navegador não suporta o codec do vídeo. | Converta o vídeo para um MP4 com codecs compatíveis com o navegador. |
