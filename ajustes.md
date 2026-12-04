# Minha avaliação sobre o site Meu Streaming

Dei uma olhada no site e no geral, achei que ficou muito bom! Gostei bastante do visual e de como as funções estão organizadas. O vídeo funciona direitinho, os botões são fáceis de entender e as mensagens de erro e sucesso ajudam bastante na hora de usar.

Mesmo assim, percebi algumas coisas que poderiam ser melhoradas para deixar o projeto ainda mais completo.

---

## O que eu gostei

- **Visual:** gostei bastante das cores roxas e da organização da página. O site também funciona bem no celular.
- **Vídeo:** o player funciona bem e permite pausar, avançar, controlar o volume e colocar em tela cheia.
- **Mensagens:** o site avisa quando uma ação dá certo ou quando acontece algum erro, facilitando o uso.
- **Envio de vídeos:** achei interessante que o sistema verifica se o arquivo está no formato correto antes de salvar.
- **Troca de vídeos:** o vídeo antigo só é apagado depois que o novo é salvo, evitando perder o arquivo.
- **Exclusão:** antes de apagar um vídeo, o site pede uma confirmação, o que evita acidentes.
- **Armazenamento:** gostei do fato de os vídeos e as informações ficarem salvos no próprio computador.

---

## O que eu melhoraria

### 1. Organizar melhor os arquivos do site&#x20;

Percebi que o visual da página está escrito dentro do `index.html`, enquanto existe um arquivo chamado `style.css` que não está sendo utilizado.

Acho que seria melhor colocar as configurações do visual dentro desse arquivo e deixar o HTML responsável pela estrutura da página.

Assim, ficaria mais fácil organizar o projeto e fazer alterações no visual quando necessário.

### 2. Permitir adicionar vários vídeos

Atualmente, o site permite cadastrar apenas um vídeo. Pensando em uma plataforma de streaming, seria interessante ter vários vídeos disponíveis.

Algumas ideias:

- Criar uma lista com todos os vídeos cadastrados.
- Mostrar o nome e a capa de cada vídeo.
- Permitir escolher qual vídeo assistir.
- Adicionar uma descrição para cada um.

Isso deixaria o site muito mais parecido com uma plataforma de streaming de verdade.

### 3. Melhorar os avisos sobre os vídeos

Percebi que nem todo vídeo enviado no formato MP4 funciona corretamente no navegador.

Por isso, seria interessante colocar um aviso explicando quais tipos de vídeo são recomendados para evitar problemas na hora de assistir.

### 4. Mostrar o andamento do envio

Senti falta de uma barra mostrando quanto falta para terminar de enviar um vídeo.

Quando o arquivo é muito grande, pode demorar um pouco e a pessoa não sabe se o site ainda está carregando.

Uma barra de progresso ajudaria bastante nesse caso.

### 5. Evitar enviar arquivos desnecessários para o GitHub

Como os vídeos ficam salvos dentro da pasta `dados`, seria interessante impedir que eles fossem enviados junto com os arquivos do projeto para o GitHub.

Também mudaria o nome do repositório para `streaming-de-video`, deixando tudo mais organizado.

### 6. Melhorar o carregamento dos vídeos

Alguns vídeos podem demorar para começar a reproduzir. Seria interessante preparar os arquivos antes de adicioná-los ao site, para facilitar o carregamento.

### 7. Adicionar uma senha

Como o site funciona apenas no próprio computador, não vejo tanta necessidade de adicionar uma senha agora.

Mas, se futuramente outras pessoas puderem acessar o site, seria interessante criar um login para evitar que qualquer pessoa consiga trocar ou excluir os vídeos.

---

## Outras ideias para o futuro

Também pensei em algumas funções que poderiam deixar o projeto ainda mais interessante:

- Mostrar o nome do vídeo na aba do navegador.
- Adicionar capas para os vídeos.
- Permitir colocar legendas.
- Criar uma barra de pesquisa.
- Separar os vídeos por categorias.
- Adicionar um contador de visualizações.
- Salvar onde a pessoa parou de assistir.
- Criar um modo escuro.

---

## Minha conclusão

No geral, gostei bastante do resultado! O site está bonito, organizado e funciona bem. Dá para perceber o cuidado com o visual e com as funções disponíveis.

As primeiras coisas que eu melhoraria seriam a organização dos arquivos, os avisos sobre os vídeos e a possibilidade de adicionar mais de um arquivo.

Acredito que, com essas mudanças, o Meu Streaming pode ficar ainda mais completo e oferecer uma experiência muito melhor para quem utilizar o site!
