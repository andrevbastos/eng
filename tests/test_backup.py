"""Cópia de segurança diária: RNF012."""
import datetime
import shutil
import sqlite3
import tkinter

import pytest

from src.aplicacao import abrir_banco
from src.backup import (
    COPIAS_MANTIDAS, BackupError, backup_diario, listar_backups, nome_backup, pasta_backups,
)
from tests.dados import DADOS_DEMANDA

# Longe de hoje: abrir_banco já faz a cópia do dia real.
DIA = datetime.date(2030, 1, 1)


def dia(n: int) -> datetime.date:
    return DIA + datetime.timedelta(days=n)


@pytest.fixture
def banco(tmp_path):
    caminho = tmp_path / "assessoria.db"
    servicos = abrir_banco(caminho)
    servicos.demandas.criar(**DADOS_DEMANDA)
    yield caminho, servicos
    servicos.fechar()


def titulos(caminho) -> list[str]:
    with sqlite3.connect(caminho) as conexao:
        return [linha[0] for linha in conexao.execute("SELECT titulo FROM demandas")]


def test_rnf012_copia_na_pasta_backups_ao_lado_do_db(banco):
    caminho, _ = banco
    copia = backup_diario(caminho, hoje=DIA)
    assert copia == caminho.parent / "backups" / "assessoria_2030-01-01.db"
    assert titulos(copia) == [DADOS_DEMANDA["titulo"]]
    with sqlite3.connect(copia) as conexao:
        assert conexao.execute("PRAGMA integrity_check").fetchone() == ("ok",)


def test_rnf012_so_a_primeira_abertura_do_dia_copia(banco):
    caminho, servicos = banco
    assert backup_diario(caminho, hoje=DIA) is not None
    servicos.demandas.criar(**{**DADOS_DEMANDA, "titulo": "Depois da cópia"})
    assert backup_diario(caminho, hoje=DIA) is None
    # A cópia do dia continua sendo a da primeira abertura.
    assert titulos(pasta_backups(caminho) / nome_backup(caminho, DIA)) == [DADOS_DEMANDA["titulo"]]
    assert backup_diario(caminho, hoje=dia(1)) is not None
    # Mais a cópia feita por abrir_banco no dia real.
    assert len(listar_backups(caminho)) == 3


def test_rnf012_mantem_as_7_mais_recentes(banco):
    caminho, _ = banco
    for n in range(10):
        backup_diario(caminho, hoje=dia(n))
    copias = listar_backups(caminho)
    assert COPIAS_MANTIDAS == 7
    assert [c.name for c in copias] == [nome_backup(caminho, dia(n)) for n in range(3, 10)]


def test_outros_arquivos_da_pasta_nao_sao_apagados(banco):
    caminho, _ = banco
    pasta = pasta_backups(caminho)
    (pasta / "anotacoes.txt").write_text("manter")
    (pasta / "outro_banco_2020-01-01.db").write_bytes(b"")
    for n in range(9):
        backup_diario(caminho, hoje=dia(n))
    assert (pasta / "anotacoes.txt").exists() and (pasta / "outro_banco_2020-01-01.db").exists()


def test_falha_na_copia_vira_backup_error_sem_arquivo_parcial(banco):
    caminho, _ = banco
    shutil.rmtree(pasta_backups(caminho))
    pasta_backups(caminho).write_text("um arquivo no lugar da pasta")
    with pytest.raises(BackupError, match="cópia de segurança"):
        backup_diario(caminho, hoje=DIA)
    assert list(caminho.parent.glob("**/*.tmp")) == []


def test_abrir_banco_faz_a_copia_e_nao_falha_se_ela_falhar(tmp_path):
    caminho = tmp_path / "assessoria.db"
    servicos = abrir_banco(caminho)
    assert servicos.aviso_backup is None
    assert len(listar_backups(caminho)) == 1
    servicos.fechar()

    bloqueado = tmp_path / "bloqueado"
    bloqueado.mkdir()
    (bloqueado / "backups").write_text("bloqueia a pasta")
    servicos = abrir_banco(bloqueado / "assessoria.db")
    assert "cópia de segurança" in servicos.aviso_backup
    servicos.demandas.criar(**DADOS_DEMANDA)  # o sistema funciona normalmente
    servicos.fechar()


def test_aviso_de_backup_na_janela_principal(tmp_path):
    ui = pytest.importorskip("src.ui.app")
    (tmp_path / "backups").write_text("bloqueia a pasta")
    try:
        app = ui.App(arquivo_config=tmp_path / "config.json")
    except tkinter.TclError as erro:
        pytest.skip(f"sem display: {erro}")
    try:
        app.usar_novo_banco(tmp_path / "assessoria.db")
        principal = app.current_view
        assert principal.aviso_backup.winfo_manager() == "pack"
        assert "Cópia de segurança" in principal.lbl_aviso_backup.cget("text")
    finally:
        app.fechar()
