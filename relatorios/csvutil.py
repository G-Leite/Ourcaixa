import csv
from decimal import Decimal

from django.http import HttpResponse

PERIGOSOS = ("=", "+", "-", "@", "\t", "\r")


def seguro(valor):
    """Evita injeção de fórmula: o Excel executa células que começam com = + - @."""
    if isinstance(valor, Decimal):  # número de verdade: vírgula decimal para o Excel pt-BR
        return str(valor).replace(".", ",")
    texto = str(valor)
    return "'" + texto if texto.startswith(PERIGOSOS) else texto


def resposta_csv(nome_arquivo, cabecalho, linhas):
    resposta = HttpResponse(content_type="text/csv; charset=utf-8")
    resposta["Content-Disposition"] = f'attachment; filename="{nome_arquivo}"'
    resposta.write("\ufeff")  # BOM: o Excel abre os acentos corretamente
    escritor = csv.writer(resposta, delimiter=";")  # ";" é o padrão do Excel em pt-BR
    escritor.writerow(cabecalho)
    for linha in linhas:
        escritor.writerow([seguro(c) for c in linha])
    return resposta