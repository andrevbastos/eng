"""Matriz de rastreabilidade (docs/rastreabilidade.md) completa e coerente com a spec."""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MATRIZ = (RAIZ / "docs" / "rastreabilidade.md").read_text(encoding="utf-8")


def ids_da_spec() -> set[str]:
    spec = (RAIZ / "requisitos.typ").read_text(encoding="utf-8")
    # IDs definidos no início de uma linha (com ou sem marcador de lista).
    return set(re.findall(r"^(?:- )?((?:RU|RS|RD|RI|RF|RNF|RE|NR|REX)\d{3})\b", spec, re.MULTILINE))


def linhas_da_matriz() -> dict[str, str]:
    return {m.group(1): m.group(0) for m in re.finditer(r"^\| ((?:RU|RS|RD|RI|RF|RNF|RE|NR|REX)\d{3}) \|.*$",
                                                        MATRIZ, re.MULTILINE)}


def test_todo_id_da_spec_tem_linha_na_matriz():
    spec = ids_da_spec()
    assert len(spec) == 83  # 11 RU, 22 RS, 7 RD, 1 RI, 17 RF, 12 RNF, 4 RE, 6 NR, 3 REX
    assert spec - set(linhas_da_matriz()) == set()


def test_matriz_nao_inventa_ids():
    assert set(linhas_da_matriz()) - ids_da_spec() == set()


def test_arquivos_citados_existem():
    citados = set(re.findall(r"`([\w./-]+\.(?:py|toml|spec|md))`", MATRIZ))
    assert citados
    assert [c for c in citados if not (RAIZ / c).exists()] == []
