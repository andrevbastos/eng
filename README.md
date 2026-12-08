# Assessoria Jurídica IFC: gestão de demandas e pareceres

Aplicação desktop para a Assessoria Jurídica do IFC. Reúne demandas, pareceres, subsídios e
documentos anexados, com tags, pesquisa tolerante a erros de digitação, alerta de prazos,
histórico de alterações e cópia de segurança diária.

Versão de **uso único**: um administrador, sem login nem perfis (NR006). A especificação
completa está em `requisitos.typ`; a relação entre requisitos, código e testes, em
[`docs/rastreabilidade.md`](docs/rastreabilidade.md).

## Usar o executável (Windows 10/11)

1. Abra `AssessoriaJuridicaIFC.exe`. Não é preciso instalar Python.
2. Na primeira vez, escolha **Criar novo banco** (indique a pasta e o nome do arquivo `.db`)
   ou **Abrir banco existente**. A escolha fica salva em
   `%APPDATA%\AssessoriaJuridicaIFC\config.json`; o botão **Trocar banco...** muda depois.
3. O sistema abre direto na aba **Demandas**.

### Onde ficam os dados

- **Banco:** um único arquivo `.db` na pasta escolhida (RS001). Para levar a outro computador,
  copie o arquivo com o programa fechado.
- **Documentos:** o sistema guarda só o *caminho* do arquivo, não uma cópia. Se o arquivo for
  movido ou renomeado, "Abrir" avisa que ele não foi encontrado; remova o anexo e anexe de novo.
- **Cópias de segurança:** na primeira abertura de cada dia, o banco é copiado para a pasta
  `backups\` ao lado do `.db`, como `<nome>_AAAA-MM-DD.db`. Ficam as 7 mais recentes (RNF012).
  Para restaurar, feche o programa e copie a cópia desejada por cima do `.db` (ou abra-a com
  **Trocar banco...**).
- **Privacidade (RD003, RD007):** os registros têm dados pessoais e podem incluir processos em
  segredo de justiça. Nesta versão o sistema não restringe a visualização; controle quem tem
  acesso ao computador, ao `.db` e à pasta `backups\`.

### Funcionalidades

- **Demandas e Pareceres:** lista à esquerda, detalhes à direita. Clique duas vezes (ou Enter)
  para abrir. Cadastro e edição acontecem no próprio painel; campos obrigatórios ficam
  destacados e **Salvar** só habilita quando tudo estiver preenchido. Datas em DD/MM/AAAA.
- **Pesquisa:** um campo só, por id (`12` ou `#12`), título, motivo, remetente, observações,
  assunto, número do parecer ou nome de tag. Tolera acentos e erros de digitação. Filtros de
  status, canal, tag e período (demandas) ou tag e ano (pareceres). Páginas de 50 itens.
- **Prazos:** demandas não concluídas com prazo em até 5 dias (contando hoje) aparecem em
  amarelo; vencidas, em vermelho. Ao abrir, uma faixa mostra o total de cada situação.
- **Documentos:** **+ Anexar** na demanda, no parecer ou no subsídio. Formatos aceitos: PDF, DOC,
  DOCX, ODT, XLSX, TXT, EML, JPG e PNG, até 50 MB. **Abrir** usa o aplicativo padrão do Windows.
  **Link** guarda um endereço do Google Drive colado à mão; com ele, aparece **Abrir no Drive**.
- **Tags:** aba **Tags** para criar, editar (nome e cor) e excluir. **Editar tags** nos detalhes,
  e **Tags** em cada subsídio e documento, para marcar e desmarcar.
- **Histórico:** cada criação, edição e exclusão fica registrada com data, hora e valor anterior,
  no fim do painel de detalhes.

## Banco de exemplo (apresentação)

`example/exemplo.db` traz dados fictícios para demonstrar o sistema: 12 demandas (vencidas,
próximas do prazo, folgadas e concluídas), 10 pareceres de 2024 a 2026, subsídios, 8 tags,
documentos anexados em `example/documentos/` (alguns com link do Drive) e histórico de
alterações. Para usar, escolha **Abrir banco existente** (ou **Trocar banco...**) e selecione o
arquivo.

Os prazos e os anexos dependem do computador e do dia em que o banco foi gerado. Antes de
apresentar, gere de novo no computador da apresentação:

```bash
uv run python example/gerar_exemplo.py
```

Assim, os prazos passam a contar a partir do dia em que o script rodar e **Abrir** encontra os
documentos.

## Desenvolvimento

Requisitos: Python 3.12+ e [uv](https://docs.astral.sh/uv/).

```bash
uv sync                 # instala as dependências (inclui pytest e pyinstaller)
uv run main.py          # executa a aplicação
uv run pytest -q        # roda os testes
```

Os testes de interface precisam de um display; sem ele, são pulados. O teste de desempenho
(RNF006) cria 10 mil demandas em memória e mede a pesquisa.

### Estrutura

```
main.py                    ponto de entrada (também do PyInstaller)
src/models/                tabelas SQLAlchemy (RS002–RS010, RS016)
src/database/base.py       engine SQLite, chaves estrangeiras, espera de 5 s por bloqueio
src/services/              camada de serviços (RS015): validação, transação, histórico,
                           pesquisa (pesquisa.py) e prazos (prazos.py)
src/backup.py              cópia de segurança diária (RNF012)
src/config.py              arquivo de configuração com o caminho do .db (RS001)
src/aplicacao.py           abre o banco e monta os serviços
src/ui/                    interface CustomTkinter; só fala com os serviços
tests/                     pytest; os nomes dos testes citam os IDs da spec
docs/rastreabilidade.md    matriz requisito → código → testes
```

Regras de arquitetura: a interface nunca acessa o banco diretamente; toda escrita acontece em
transação e gera linhas em `historico_alteracoes`; se o `.db` ficar bloqueado por mais de 5 s,
nada é gravado e o formulário continua preenchido.

## Gerar o executável (RNF011)

No **Windows**, a partir desta pasta:

```bat
uv sync
uv run pyinstaller AssessoriaJuridicaIFC.spec --noconfirm
```

O resultado é um arquivo único, `dist\AssessoriaJuridicaIFC.exe`, sem console. O PyInstaller
só gera executáveis para o sistema em que roda: o `.exe` precisa ser gerado no Windows.

Conferência sugerida depois do build:

1. Abrir o `.exe` num computador sem Python e criar um banco novo.
2. Cadastrar uma demanda, anexar um PDF e clicar em **Abrir**.
3. Conferir se a pasta `backups\` apareceu ao lado do `.db`.
4. Conferir a fonte da interface (Segoe UI) em 1366×768.

Alguns antivírus desconfiam de executáveis PyInstaller de arquivo único sem assinatura; se isso
acontecer, adicione uma exceção para o `.exe`.

## Fora desta versão

Envio automático ao Google Drive (REX001/RF017), extração de texto de PDFs (REX002), e-mail com
prazos (REX003), múltiplos usuários e perfis (RS014, RS021, RF012, RF013, RNF008, RNF009).
