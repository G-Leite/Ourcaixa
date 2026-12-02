import shutil
import sqlite3
import tempfile
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.core.management import call_command

TABELAS_ESPERADAS = {"django_migrations", "catalogo_produto", "estoque_movimentacao", "financeiro_lancamento"}


class BackupInvalido(Exception):
    pass


def banco_atual() -> Path:
    return Path(settings.DATABASES["default"]["NAME"])


def exportar() -> Path:
    """Cópia consistente via API de backup do SQLite (segura mesmo com o banco em uso)."""
    destino = Path(tempfile.mkdtemp()) / f"ourcaixa-backup-{datetime.now():%Y%m%d-%H%M}.sqlite3"
    with sqlite3.connect(banco_atual()) as origem, sqlite3.connect(destino) as copia:
        origem.backup(copia)
    return destino


def validar(arquivo: Path):
    try:
        con = sqlite3.connect(f"file:{arquivo}?mode=ro", uri=True)
        try:
            if con.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise BackupInvalido("O arquivo está corrompido.")
            tabelas = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        finally:
            con.close()
    except sqlite3.DatabaseError as erro:
        raise BackupInvalido("Este arquivo não é um backup do Ourcaixa.") from erro
    if not TABELAS_ESPERADAS <= tabelas:
        raise BackupInvalido("Este arquivo não é um backup do Ourcaixa.")


def importar(arquivo: Path):
    validar(arquivo)
    # Rede de segurança: guarda o banco atual antes de sobrescrever
    pasta = settings.DATA_DIR / "backups"
    pasta.mkdir(exist_ok=True)
    shutil.copy2(banco_atual(), pasta / f"antes-da-importacao-{datetime.now():%Y%m%d-%H%M%S}.sqlite3")
    with sqlite3.connect(arquivo) as origem, sqlite3.connect(banco_atual()) as destino:
        origem.backup(destino)
    call_command("migrate", verbosity=0)  # backup de versão antiga é atualizado (RNF04)