import time

_ultimo_sinal = None


def registrar():
    global _ultimo_sinal
    _ultimo_sinal = time.monotonic()


def segundos_sem_sinal():
    """None = a página ainda não enviou nenhum sinal."""
    return None if _ultimo_sinal is None else time.monotonic() - _ultimo_sinal