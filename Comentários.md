# Devolutiva formativa — B4 da SA

**Estudante:** Helena Gonçalves Cordeiro  
**Turma:** Rio Negrinho — Manhã  
**Unidade Curricular:** Programação de Aplicativos  
**Projeto:** Meu Streaming — Sistema de Streaming de Vídeo  
**Atividade:** Banco de dados e operações CRUD  
**Referência da revisão:** 03/12/2026  
**Commit analisado:** `a758d8ad`  
**Arquivos analisados:** `interface/app.py`, `interface/index.html` e diretório `banco_de_dados/`

## O que você já conseguiu desenvolver

Helena, a nova versão do seu projeto apresenta uma evolução significativa em relação à entrega anterior.

Na última avaliação, a interface já apresentava formulários e componentes destinados ao gerenciamento de vídeos. Entretanto, ainda era necessário demonstrar a integração dessas funcionalidades com o Python.

Nesta entrega, você disponibilizou um servidor HTTP desenvolvido em Python, utilizando SQLite para armazenar as informações dos vídeos e o sistema de arquivos para manter o conteúdo audiovisual.

Essa abordagem permite separar os metadados do vídeo, como nome, descrição e tamanho, do próprio arquivo MP4.

Pontos positivos identificados:

- Utilização do SQLite como mecanismo de persistência.
- Criação automática da tabela `videos`.
- Implementação das quatro operações CRUD.
- Utilização de consultas SQL parametrizadas.
- Desenvolvimento de funções específicas para cada operação.
- Integração entre formulários HTML e servidor Python.
- Utilização de transações com COMMIT e ROLLBACK.
- Tratamento de exceções relacionadas ao banco de dados.
- Validação dos arquivos MP4.
- Utilização de UUID para identificar os arquivos armazenados.
- Controle de operações simultâneas.
- Limpeza de arquivos temporários e órfãos.
- Utilização de comentários e docstrings para documentar o código.

A utilização de um servidor HTTP da biblioteca padrão do Python, em vez do Flask, é válida para os objetivos desta atividade.

## Comparação com a devolutiva anterior

### 1. Implementação do código Python — ATENDIDO

Na avaliação anterior, a estrutura da interface estava disponível, mas o código necessário para processar suas funcionalidades ainda não havia sido demonstrado adequadamente.

A nova versão apresenta o arquivo `interface/app.py`, responsável pelo servidor, banco de dados, gerenciamento dos arquivos e processamento das solicitações.

### 2. Integração entre interface e Python — ATENDIDO NO CÓDIGO

Os formulários HTML utilizam as seguintes rotas:

- `/adicionar`
- `/editar`
- `/substituir`
- `/excluir`

Essas operações estão associadas às funcionalidades implementadas no servidor Python.

### 3. Persistência das informações — ATENDIDO

O sistema utiliza o banco `meu_streaming.db`, criado automaticamente no diretório `dados`.

As informações cadastradas deixam de depender exclusivamente da execução da aplicação.

### 4. Implementação das operações CRUD — ATENDIDO

Foram identificadas as seguintes funções:

| Operação | Função |
|---|---|
| Create | `cadastrar_video()` |
| Read | `obter_video()` |
| Update | `editar_video()` |
| Update | `substituir_video()` |
| Delete | `excluir_video()` |

Essas funções representam as quatro operações fundamentais trabalhadas na atividade.

## Aspectos técnicos que merecem destaque

### 5. Separação entre banco de dados e arquivos

O sistema não armazena diretamente todo o conteúdo do vídeo dentro do SQLite.

O banco mantém informações como:

- Identificador.
- Nome.
- Descrição.
- Data de cadastro.
- Nome do arquivo armazenado.
- Nome original.
- Tamanho.
- Formato.

O arquivo MP4 permanece em um diretório específico.

Essa estratégia evita que arquivos de grandes dimensões precisem ser armazenados diretamente dentro do banco.

### 6. Tratamento de transações

A função `transacao()` utiliza os comandos:

    BEGIN IMMEDIATE
    COMMIT
    ROLLBACK

Esse recurso permite controlar alterações no banco e desfazer operações quando ocorre uma falha.

Um exemplo interessante está na função `substituir_video()`.

O sistema procura salvar o novo vídeo, atualizar o registro no banco e somente depois remover o arquivo anterior.

Caso a atualização do banco falhe, o novo arquivo é removido e o vídeo anterior é preservado.

Essa organização demonstra preocupação com a consistência das informações.

### 7. Controle de operações simultâneas

O código utiliza:

    LOCK = threading.Lock()

Esse recurso procura impedir que duas operações de alteração sejam executadas simultaneamente sobre o mesmo registro e arquivo.

Na apresentação final, procure explicar por que esse controle é importante quando o servidor consegue atender mais de uma solicitação ao mesmo tempo.

## O que precisa ser corrigido

### 8. Corrigir as instruções de execução

A documentação inicial do código apresenta o comando:

    python meu_streaming.py

Entretanto, o arquivo publicado no repositório possui o nome `app.py`.

**Como melhorar:** atualizar as instruções para corresponder ao arquivo existente.

Executando a partir da raiz do repositório:

    python interface/app.py

No macOS, caso necessário:

    python3 interface/app.py

Depois, acessar:

    http://127.0.0.1:8000

O README também deve apresentar essas instruções.

### 9. Documentar a estrutura SQL

Os arquivos `banco_de_dados/estrutura.sql` e `banco_de_dados/crud.sql` permanecem vazios.

Isso não significa que o banco de dados não foi implementado, pois os comandos SQL estão presentes no Python.

Entretanto, seria interessante disponibilizar nesses arquivos exemplos da estrutura utilizada e das operações realizadas.

Dessa forma, outro desenvolvedor poderá compreender o modelo do banco sem precisar localizar todos os comandos dentro do servidor.

### 10. Compreender a limitação de um único vídeo

A tabela possui a seguinte restrição:

    id INTEGER PRIMARY KEY CHECK (id = 1)

Essa definição permite armazenar apenas um registro de vídeo.

A restrição é coerente caso o objetivo seja disponibilizar um único vídeo por vez.

Entretanto, um sistema de streaming com catálogo precisaria permitir diferentes identificadores.

Caso deseje ampliar o projeto futuramente, considere:

- Utilizar identificadores automáticos.
- Permitir o cadastro de vários vídeos.
- Criar uma página de catálogo.
- Consultar vídeos individualmente.
- Editar ou excluir registros pelo identificador.

Não é necessário implementar essas funcionalidades adicionais para atender aos requisitos básicos da B4.

### 11. Organizar os arquivos do projeto

O servidor possui mais de 800 linhas, reunindo diferentes responsabilidades.

Entre elas:

- Configuração do servidor.
- Banco de dados.
- Validação dos arquivos.
- Processamento de uploads.
- Renderização da interface.
- Reprodução de vídeo.
- Tratamento de erros.

Uma possível organização futura seria:

    interface/
        app.py
        database.py
        armazenamento.py
        validacoes.py
        index.html
        dados/

A separação deve ser realizada gradualmente, preservando as funcionalidades existentes.

### 12. Evitar publicar arquivos de vídeo desnecessários

O repositório contém arquivos MP4 em diferentes diretórios.

Verifique quais arquivos são necessários para demonstrar o funcionamento do projeto.

Utilize o `.gitignore` para evitar publicar bancos locais, arquivos temporários e vídeos gerados durante a utilização da aplicação, quando não forem necessários para a demonstração.

## Testes recomendados

| Teste | Resultado esperado |
|---|---|
| Executar o servidor com banco vazio | O SQLite e a tabela são criados automaticamente |
| Cadastrar um vídeo MP4 válido | O arquivo e seus metadados são armazenados |
| Consultar o vídeo cadastrado | As informações aparecem na interface |
| Alterar nome e descrição | O registro recebe os novos valores |
| Reiniciar o servidor | O vídeo e seus dados continuam disponíveis |
| Enviar arquivo inválido | O sistema rejeita o arquivo |
| Substituir o vídeo | O novo arquivo é registrado corretamente |
| Simular falha durante a substituição | O vídeo anterior permanece preservado |
| Excluir o vídeo | O registro e o arquivo correspondente são removidos |
| Tentar cadastrar dois vídeos | A restrição de um único vídeo é respeitada |
| Tentar duas alterações simultâneas | O sistema mantém a consistência dos dados |

## Prioridades para a entrega final

- [ ] Corrigir as instruções de execução.
- [ ] Documentar a estrutura do banco de dados.
- [ ] Demonstrar as quatro operações CRUD.
- [ ] Verificar a persistência após reiniciar o servidor.
- [ ] Testar a substituição e exclusão dos vídeos.
- [ ] Revisar os arquivos publicados no GitHub.
- [ ] Explicar o funcionamento das transações.
- [ ] Explicar o controle de operações simultâneas.
- [ ] Demonstrar compreensão das principais funções utilizadas.

## Mensagem final

Helena, a nova entrega representa uma evolução importante em relação às versões anteriores do Meu Streaming.

O projeto deixou de apresentar apenas os componentes visuais e passou a possuir uma implementação responsável pelo armazenamento, gerenciamento e reprodução dos vídeos.

A utilização de transações, validações de arquivos e mecanismos de controle de operações simultâneas apresenta conceitos que ultrapassam os requisitos fundamentais desta atividade.

Na apresentação final, procure demonstrar que compreende esses recursos e consegue explicar as decisões adotadas no código.

Explique principalmente como o Python utiliza o SQLite para armazenar as informações dos vídeos e como o sistema mantém a relação entre os registros do banco e os arquivos armazenados no computador.

Priorize a demonstração das funcionalidades existentes, a documentação e os testes, sem ampliar desnecessariamente o escopo do projeto.
