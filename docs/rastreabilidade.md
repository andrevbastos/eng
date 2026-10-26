# Matriz de rastreabilidade

Relaciona cada ID de `requisitos.typ` ao código que o implementa e aos testes que o verificam.
Caminhos relativos à raiz do projeto. O teste `tests/test_rastreabilidade.py` confere que todo
ID da especificação aparece aqui e que todo arquivo citado existe.

Situação: **Atendido**, **Removido** (retirado na versão de uso único), **Fora** (fora desta
rodada) ou **Não requisito** (o sistema não deve fazer; verificado pela ausência).

## Requisitos de usuário

| ID | Resumo | Atendido por | Situação |
|---|---|---|---|
| RU001 | Registrar onde o documento está | RS001, RS005, RS022 | Atendido |
| RU002 | Documentos jurídicos e pareceres separados | RS002, RS003, RS004 | Atendido |
| RU003 | Campo de observações | RS002, RS003 (`observacoes`) | Atendido |
| RU004 | Tags para organizar | RS006–RS010, RF005 | Atendido |
| RU005 | Pesquisa simples com filtros | RS011, RS018 | Atendido |
| RU006 | Tudo de uma demanda na mesma tela | RS012, RS015, RS017 | Atendido |
| RU007 | Tema escuro | RS013 | Atendido |
| RU008 | Único usuário, sem login | NR006 | Atendido |
| RU009 | Demandas perto do prazo | RS019, RF015 | Atendido |
| RU010 | Quando mudou e valor anterior | RS016, RF014 | Atendido |
| RU011 | Abrir documentos pelo sistema ou Drive | RS005, RS020, RF011 | Atendido |

## Requisitos de sistema

| ID | Resumo | Implementação | Testes | Situação |
|---|---|---|---|---|
| RS001 | SQLite em um arquivo, pasta configurável | `src/database/base.py`, `src/config.py`, `src/aplicacao.py`, `src/ui/views/configuracao_banco.py` | `tests/test_config.py`, `tests/test_app_ui.py` | Atendido |
| RS002 | Tabela Pareceres | `src/models/pareceres.py` | `tests/test_models.py` | Atendido |
| RS003 | Tabela Demandas | `src/models/demandas.py` | `tests/test_models.py` | Atendido |
| RS004 | Tabela Subsídios | `src/models/subsidios.py` | `tests/test_models.py` | Atendido |
| RS005 | Tabela Documentos | `src/models/documentos.py` | `tests/test_models.py` | Atendido |
| RS006 | Tabela Tags | `src/models/tags.py`, `src/services/tags.py` | `tests/test_models.py`, `tests/test_servico_tags.py` | Atendido |
| RS007 | Tags_Demandas | `src/models/tags.py` | `tests/test_models.py` | Atendido |
| RS008 | Tags_Pareceres | `src/models/tags.py` | `tests/test_models.py` | Atendido |
| RS009 | Tags_Subsidios | `src/models/tags.py` | `tests/test_models.py` | Atendido |
| RS010 | Tags_Documentos | `src/models/tags.py` | `tests/test_models.py`, `tests/test_servico_tags.py` | Atendido |
| RS011 | Pesquisa fuzzy (limiar 70) com filtros | `src/services/pesquisa.py`, `src/services/demandas.py`, `src/services/pareceres.py`, `src/ui/views/aba.py` | `tests/test_servico_pesquisa.py`, `tests/test_ui_pesquisa.py` | Atendido |
| RS012 | Abas, lista à esquerda, detalhes à direita | `src/ui/views/principal.py`, `src/ui/views/aba.py`, `src/ui/views/detalhe.py` | `tests/test_ui_abas.py`, `tests/test_app_ui.py` | Atendido |
| RS013 | Tema escuro, contraste ≥ 4,5:1 | `src/ui/theme.py`, `src/ui/widgets.py` | `tests/test_tema.py` | Atendido |
| RS014 | Usuários e perfis | — | — | Removido |
| RS015 | Camada de serviços | `src/services/` (`src/services/base.py`), `src/aplicacao.py` | `tests/test_servico_demandas.py`, `tests/test_servico_pareceres.py`, `tests/test_servico_subsidios_documentos.py` | Atendido |
| RS016 | Historico_Alteracoes | `src/models/historico.py`, `src/services/historico.py` | `tests/test_servico_historico.py` | Atendido |
| RS017 | Validação de formulários | `src/services/base.py`, `src/ui/views/formulario.py`, `src/ui/widgets.py` | `tests/test_servico_demandas.py`, `tests/test_servico_pareceres.py`, `tests/test_ui_abas.py` | Atendido |
| RS018 | Paginação de 50, "Nenhum resultado encontrado" | `src/services/pesquisa.py`, `src/ui/views/aba.py` | `tests/test_servico_pesquisa.py`, `tests/test_ui_pesquisa.py` | Atendido |
| RS019 | Destaque de prazo (amarelo/vermelho) e total ao abrir | `src/services/prazos.py`, `src/ui/views/demandas.py`, `src/ui/views/principal.py` | `tests/test_servico_prazos.py`, `tests/test_ui_prazos_anexos_tags.py` | Atendido |
| RS020 | "Abrir" e "Abrir no Drive" | `src/ui/sistema.py`, `src/ui/views/detalhe.py`, `src/services/documentos.py` | `tests/test_ui_prazos_anexos_tags.py`, `tests/test_servico_prazos.py` | Atendido |
| RS021 | Ocultação por perfil | — | — | Removido |
| RS022 | Anexos até 50 MB, formatos do RD001 | `src/services/documentos.py`, `src/ui/views/aba.py` | `tests/test_servico_subsidios_documentos.py`, `tests/test_ui_prazos_anexos_tags.py` | Atendido |

## Requisitos de domínio e de interface

| ID | Resumo | Implementação | Testes | Situação |
|---|---|---|---|---|
| RD001 | Formatos PDF, DOC, DOCX, ODT, XLSX, TXT, EML, JPG, PNG | `src/models/documentos.py`, `src/services/documentos.py` | `tests/test_servico_subsidios_documentos.py` | Atendido |
| RD002 | Data limite obrigatória | `src/models/demandas.py`, `src/services/demandas.py` | `tests/test_servico_demandas.py` | Atendido |
| RD003 | Segredo de justiça só informativo | `src/models/demandas.py`, `src/ui/views/demandas.py` | `tests/test_ui_abas.py` | Atendido |
| RD004 | Número de parecer único | `src/models/pareceres.py`, `src/services/pareceres.py` | `tests/test_servico_pareceres.py`, `tests/test_ui_abas.py` | Atendido |
| RD005 | Concluir só após assinatura do Reitor | `src/services/demandas.py` (status livre, reabertura permitida) | `tests/test_servico_demandas.py` | Atendido (não imposto, decisão da sessão 0) |
| RD006 | Canais de entrada | `src/models/demandas.py` (`CANAIS_ORIGEM`) | `tests/test_models.py` | Atendido |
| RD007 | Dados pessoais (LGPD) | Armazenamento local (RNF001, NR001); acesso ao .db controlado pela Assessoria (RD003) | — | Atendido |
| RI001 | Google Drive API v3 | — | — | Fora (REX001) |

## Requisitos funcionais

| ID | Resumo | Implementação | Testes | Situação |
|---|---|---|---|---|
| RF001 | CRUD de demandas | `src/services/demandas.py`, `src/ui/views/demandas.py` | `tests/test_servico_demandas.py`, `tests/test_ui_abas.py` | Atendido |
| RF002 | CRUD de pareceres | `src/services/pareceres.py`, `src/ui/views/pareceres.py` | `tests/test_servico_pareceres.py`, `tests/test_ui_abas.py` | Atendido |
| RF003 | CRUD de subsídios | `src/services/subsidios.py`, `src/ui/views/demandas.py` | `tests/test_servico_subsidios_documentos.py`, `tests/test_ui_abas.py` | Atendido |
| RF004 | Anexar e remover documentos | `src/services/documentos.py`, `src/ui/views/aba.py` | `tests/test_servico_subsidios_documentos.py`, `tests/test_ui_prazos_anexos_tags.py` | Atendido |
| RF005 | CRUD e associação de tags | `src/services/tags.py`, `src/services/base.py`, `src/ui/views/tags.py` | `tests/test_servico_tags.py`, `tests/test_ui_prazos_anexos_tags.py` | Atendido |
| RF006 | Pesquisa por texto a cada termo | `src/services/pesquisa.py`, `src/ui/views/aba.py` | `tests/test_servico_pesquisa.py`, `tests/test_ui_pesquisa.py` | Atendido |
| RF007 | Filtros de status, tag, canal e datas | `src/services/demandas.py`, `src/services/pareceres.py`, `src/ui/widgets.py` | `tests/test_servico_pesquisa.py`, `tests/test_ui_pesquisa.py` | Atendido |
| RF008 | Localizar por id, título ou número | `src/services/pesquisa.py` | `tests/test_servico_pesquisa.py`, `tests/test_ui_pesquisa.py` | Atendido |
| RF009 | Paginação e limpar filtros | `src/services/pesquisa.py`, `src/ui/views/aba.py` | `tests/test_servico_pesquisa.py`, `tests/test_ui_pesquisa.py` | Atendido |
| RF010 | Clique duplo abre os detalhes | `src/ui/views/aba.py`, `src/ui/views/detalhe.py` | `tests/test_ui_abas.py` | Atendido |
| RF011 | Abrir no aplicativo padrão ou no navegador | `src/ui/sistema.py`, `src/ui/views/aba.py` | `tests/test_ui_prazos_anexos_tags.py` | Atendido |
| RF012 | Login e gestão de usuários | — | — | Removido |
| RF013 | Ocultação de dados sigilosos | — | — | Removido |
| RF014 | Histórico de alterações | `src/services/historico.py`, `src/ui/formatos.py`, `src/ui/views/detalhe.py` | `tests/test_servico_historico.py`, `tests/test_formatos.py`, `tests/test_ui_abas.py` | Atendido |
| RF015 | Destacar prazos e total ao iniciar | `src/services/prazos.py`, `src/ui/views/principal.py` | `tests/test_servico_prazos.py`, `tests/test_ui_prazos_anexos_tags.py` | Atendido |
| RF016 | Validar antes de salvar | `src/ui/views/formulario.py`, `src/services/base.py` | `tests/test_ui_abas.py`, `tests/test_servico_demandas.py` | Atendido |
| RF017 | Enviar documentos ao Drive | — | — | Fora (REX001) |

## Requisitos não funcionais

| ID | Resumo | Implementação | Testes | Situação |
|---|---|---|---|---|
| RNF001 | Python 3.12+, SQLite, SQLAlchemy 2 | `pyproject.toml`, `src/database/base.py` | `tests/test_models.py` | Atendido |
| RNF002 | CustomTkinter escuro, 1366×768 | `src/ui/theme.py`, `src/ui/app.py` | `tests/test_app_ui.py`, `tests/test_tema.py` | Atendido |
| RNF003 | Fuzzy com rapidfuzz | `src/services/pesquisa.py` | `tests/test_servico_pesquisa.py` | Atendido |
| RNF004 | Drive via google-api-python-client | — | — | Fora (REX001) |
| RNF005 | Leitura de PDF | — | — | Fora (REX002) |
| RNF006 | Pesquisa ≤ 1 s com 10 mil; detalhes ≤ 2 s | `src/services/pesquisa.py` | `tests/test_servico_pesquisa.py` | Atendido |
| RNF007 | Abrir documento em 3 interações | `src/ui/views/demandas.py`, `src/ui/views/detalhe.py` | `tests/test_ui_prazos_anexos_tags.py` | Atendido |
| RNF008 | Senhas e criptografia | — | — | Removido |
| RNF009 | Escritas concorrentes | — | — | Removido |
| RNF010 | Formatos do RD001 até 50 MB | `src/models/documentos.py`, `src/services/documentos.py` | `tests/test_servico_subsidios_documentos.py` | Atendido |
| RNF011 | Executável Windows via PyInstaller | `AssessoriaJuridicaIFC.spec`, `main.py` | build manual (ver `README.md`) | Atendido (build final no Windows) |
| RNF012 | Backup diário, 7 cópias | `src/backup.py`, `src/aplicacao.py` | `tests/test_backup.py` | Atendido |

## Requisitos esperados, não requisitos e excitantes

| ID | Resumo | Atendido por | Situação |
|---|---|---|---|
| RE001 | Cadastro em um único sistema | RF001–RF004 | Atendido |
| RE002 | Tags, pesquisa e filtros | RF005–RF008 | Atendido |
| RE003 | Histórico de alterações | RF014 | Atendido |
| RE004 | Desktop escuro, local, sem servidor | RNF001, RNF002, RNF011 | Atendido |
| NR001 | Sem web nem hospedagem | Aplicação desktop com `.db` local | Não requisito |
| NR002 | Sem Kanban nem janelas flutuantes | Formulários e seletores no painel da direita | Não requisito |
| NR003 | Sem assinatura digital | Só o status é registrado | Não requisito |
| NR004 | Sem importação de SIGAA/SEI/e-mail | Cadastro manual | Não requisito |
| NR005 | Sem versão mobile | — | Não requisito |
| NR006 | Sem login, perfis ou usuários | `src/ui/app.py` abre direto na janela principal | Não requisito |
| REX001 | Envio automático ao Drive | — | Fora |
| REX002 | Extração de texto de PDFs | — | Fora |
| REX003 | E-mail com prazos | — | Fora |
