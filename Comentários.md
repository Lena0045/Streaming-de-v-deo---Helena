
# Devolutiva – Atividade 04 | Produto Final

**Aluna:** Helena Gonçalves Cordeiro  
**Projeto:** Meu Streaming – Sistema de Streaming de Vídeo  
**Colega responsável pela avaliação em dupla:** Yohana

## Evolução do projeto

Helena, ao analisar a versão final do Meu Streaming, percebe-se uma evolução importante na estrutura do aplicativo, principalmente na integração entre a interface, o servidor Python e o banco de dados.

O projeto não se limita à reprodução de vídeos. A aplicação também permite cadastrar, consultar, editar, substituir e excluir arquivos, mantendo suas informações armazenadas no SQLite.

Um aspecto particularmente interessante é o cuidado com a substituição dos vídeos. O arquivo anterior somente é removido depois que o novo arquivo foi recebido e validado, reduzindo o risco de perda das informações.

A documentação também merece destaque por apresentar detalhadamente as funcionalidades, tecnologias, limitações e características do sistema.

## Pontos positivos

- Integração efetiva entre HTML, Python e SQLite.
- Implementação completa das quatro operações CRUD.
- Validação da estrutura interna dos arquivos MP4.
- Utilização de transações para preservar a integridade das informações.
- Tratamento de exceções relacionadas ao banco de dados e ao armazenamento.
- Processamento de arquivos grandes em blocos.
- Suporte a HTTP Range, permitindo avançar e retroceder na reprodução.
- Interface visual responsiva e coerente com a proposta.
- Confirmação antes da exclusão de vídeos.
- Utilização de mensagens de sucesso e erro.
- Documentação detalhada das funcionalidades.
- Atualização do arquivo .gitignore após a avaliação em dupla.

## Pontos que precisam ser aprimorados

### Testes unitários

Apesar da quantidade de validações implementadas, não foram identificados testes unitários no repositório.

Considerando a estrutura do Meu Streaming, seria possível implementar testes para verificar:

- Cadastro de um vídeo válido.
- Rejeição de arquivos que não sejam MP4.
- Rejeição de arquivos incompletos ou corrompidos.
- Atualização do nome e da descrição.
- Substituição de vídeos sem perda do arquivo anterior em caso de erro.
- Exclusão do vídeo e do respectivo registro no banco.
- Persistência das informações após reiniciar a aplicação.
- Interpretação dos intervalos de reprodução HTTP Range.

É importante registrar os resultados obtidos, demonstrando que cada funcionalidade se comporta conforme o esperado.

### Organização dos arquivos

Conforme observado pela Yohana, o CSS continua incorporado diretamente ao index.html, apesar da existência de um arquivo style.css.

Separar a estrutura HTML da estilização CSS facilitaria futuras alterações e contribuiria para a manutenção do projeto.

Também seria interessante dividir o servidor Python em módulos específicos para gerenciamento do banco, validação de arquivos, armazenamento e atendimento das requisições HTTP.

### Banco de dados

O banco SQLite está corretamente implementado dentro do código Python.

Entretanto, os arquivos estrutura.sql e crud.sql permanecem vazios, apesar de serem destinados à documentação da estrutura e das operações realizadas no banco.

Atualmente, o sistema foi desenvolvido para permitir apenas um vídeo cadastrado por vez.

Embora essa característica esteja documentada, a possibilidade de armazenar vários vídeos seria uma evolução interessante, aproximando o aplicativo de uma plataforma de streaming convencional.

### Controle de versão

A atualização do arquivo .gitignore foi uma resposta adequada à sugestão apresentada pela Yohana.

Entretanto, os vídeos anteriormente enviados continuam presentes no repositório.

É necessário compreender que o Git não deixa automaticamente de rastrear arquivos que já foram versionados após sua inclusão no .gitignore.

### Documentação

O README apresenta uma documentação bastante completa, sendo um dos pontos fortes do projeto.

Entretanto, algumas instruções ainda fazem referência ao arquivo meu_streaming.py, enquanto a versão atual utiliza interface/app.py.

Essas informações precisam ser atualizadas para que qualquer pessoa consiga executar o projeto seguindo apenas a documentação.

## Avaliação em dupla

A avaliação realizada pela Yohana foi pertinente e apresentou observações relacionadas à experiência do usuário, à organização dos arquivos e à evolução das funcionalidades.

Foi possível identificar que algumas recomendações foram consideradas, especialmente aquelas relacionadas ao controle de versão e à organização do armazenamento.

Outras sugestões permanecem pendentes, como a separação do CSS, o acompanhamento do progresso de envio e a possibilidade de cadastrar vários vídeos.

Essas melhorias podem contribuir significativamente para a evolução futura do Meu Streaming.

## Considerações finais

O Meu Streaming demonstra uma boa aplicação dos conhecimentos de programação, integração com banco de dados, tratamento de exceções e desenvolvimento de interfaces.

A aplicação possui uma estrutura técnica interessante, especialmente no gerenciamento dos arquivos de vídeo e na preocupação com a integridade das informações.

Nesta etapa, o principal ponto de melhoria está na implementação de testes automatizados e na apresentação de evidências que comprovem a qualidade e a estabilidade do aplicativo.

Continue aprimorando o projeto, buscando manter a organização do código e garantindo que as novas funcionalidades sejam acompanhadas de testes e documentação atualizada.
