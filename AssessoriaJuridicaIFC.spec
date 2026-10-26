# -*- mode: python ; coding: utf-8 -*-
"""
Executável único para Windows 10/11, sem exigir Python instalado (RNF011).

Gerar (no Windows, a partir desta pasta):
    uv sync
    uv run pyinstaller AssessoriaJuridicaIFC.spec --noconfirm

Saída: dist/AssessoriaJuridicaIFC.exe
"""
from PyInstaller.utils.hooks import collect_data_files

NOME = "AssessoriaJuridicaIFC"

a = Analysis(
    ["main.py"],
    pathex=["."],
    binaries=[],
    # O CustomTkinter carrega temas (.json) e fontes do próprio pacote.
    datas=collect_data_files("customtkinter"),
    hiddenimports=["sqlalchemy.dialects.sqlite"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # Bibliotecas fora desta rodada (REX001–REX003) e ferramentas de teste.
    excludes=["pytest", "googleapiclient", "pdfplumber", "pypdf"],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name=NOME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    runtime_tmpdir=None,
    console=False,  # aplicação de janela, sem terminal
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
