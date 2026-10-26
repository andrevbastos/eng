"""Montagem da aplicação: abre o .db configurado, faz a cópia do dia e entrega os serviços à interface (RS001, RS015, RNF012)."""
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import Engine
from sqlalchemy.exc import DatabaseError, OperationalError

from src.backup import BackupError, backup_diario
from src.config import ConfiguracaoError
from src.database.base import criar_engine, criar_fabrica_sessoes, criar_tabelas
from src.services import DemandaService, DocumentoService, ParecerService, SubsidioService, TagService


@dataclass
class Servicos:
    caminho_db: Path
    engine: Engine
    demandas: DemandaService
    pareceres: ParecerService
    subsidios: SubsidioService
    documentos: DocumentoService
    tags: TagService
    # Falha da cópia de segurança do dia (RNF012): o sistema abre mesmo assim e avisa.
    aviso_backup: str | None = None

    def fechar(self) -> None:
        self.engine.dispose()


def abrir_banco(caminho_db: Path) -> Servicos:
    """Abre (ou cria) o .db e garante que as tabelas existam."""
    engine = criar_engine(caminho_db)
    try:
        criar_tabelas(engine)
    except (OperationalError, DatabaseError) as erro:
        engine.dispose()
        raise ConfiguracaoError(f"Não foi possível abrir o banco {caminho_db}: {erro.orig}") from erro
    aviso_backup = None
    try:
        backup_diario(caminho_db)
    except BackupError as erro:
        aviso_backup = str(erro)
    fabrica = criar_fabrica_sessoes(engine)
    return Servicos(
        caminho_db=Path(caminho_db),
        engine=engine,
        demandas=DemandaService(fabrica),
        pareceres=ParecerService(fabrica),
        subsidios=SubsidioService(fabrica),
        documentos=DocumentoService(fabrica),
        tags=TagService(fabrica),
        aviso_backup=aviso_backup,
    )
