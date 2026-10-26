"""Cópia de segurança diária do .db (RNF012).

Na primeira abertura de cada dia, o banco é copiado para a pasta `backups/`
ao lado do .db (decisão da sessão 0), com o nome `<nome>_AAAA-MM-DD.db`.
Ficam as 7 cópias mais recentes. A cópia usa a API de backup do SQLite, que
gera um arquivo consistente mesmo com o banco aberto.
"""
import datetime
import re
import sqlite3
from pathlib import Path

PASTA_BACKUPS = "backups"
COPIAS_MANTIDAS = 7
ESPERA_BLOQUEIO_S = 5.0


class BackupError(Exception):
    pass


def pasta_backups(caminho_db: Path) -> Path:
    return Path(caminho_db).parent / PASTA_BACKUPS


def nome_backup(caminho_db: Path, dia: datetime.date) -> str:
    return f"{Path(caminho_db).stem}_{dia.isoformat()}.db"


def listar_backups(caminho_db: Path) -> list[Path]:
    """Cópias deste banco, da mais antiga à mais recente."""
    pasta = pasta_backups(caminho_db)
    if not pasta.is_dir():
        return []
    padrao = re.compile(re.escape(Path(caminho_db).stem) + r"_\d{4}-\d{2}-\d{2}\.db")
    return sorted(p for p in pasta.iterdir() if p.is_file() and padrao.fullmatch(p.name))


def backup_diario(caminho_db: Path, hoje: datetime.date | None = None) -> Path | None:
    """Cria a cópia de hoje, se ainda não existir, e apaga as excedentes.

    Devolve o caminho da cópia criada, ou None se a de hoje já existia.
    Levanta BackupError se não for possível copiar.
    """
    hoje = hoje or datetime.date.today()
    caminho_db = Path(caminho_db)
    destino = pasta_backups(caminho_db) / nome_backup(caminho_db, hoje)
    if destino.exists():
        return None
    temporario = destino.with_suffix(".db.tmp")
    try:
        destino.parent.mkdir(exist_ok=True)
        origem = sqlite3.connect(caminho_db, timeout=ESPERA_BLOQUEIO_S)
        try:
            copia = sqlite3.connect(temporario)
            try:
                origem.backup(copia)
            finally:
                copia.close()
        finally:
            origem.close()
        # Só aparece com o nome final quando está completa.
        temporario.replace(destino)
    except (OSError, sqlite3.Error) as erro:
        try:
            temporario.unlink(missing_ok=True)
        except OSError:
            pass  # a pasta nem chegou a existir
        raise BackupError(f"Não foi possível criar a cópia de segurança em {destino.parent}: {erro}") from erro
    remover_excedentes(caminho_db)
    return destino


def remover_excedentes(caminho_db: Path, manter: int = COPIAS_MANTIDAS) -> list[Path]:
    """Apaga as cópias mais antigas além das `manter` mais recentes."""
    excedentes = listar_backups(caminho_db)[:-manter]
    for copia in excedentes:
        try:
            copia.unlink(missing_ok=True)
        except OSError:
            pass  # tenta de novo na próxima cópia; não impede o uso do sistema
    return excedentes
