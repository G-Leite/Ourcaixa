from datetime import date, datetime
from decimal import Decimal

from django.shortcuts import render

from catalogo.selectors import produtos_com_saldo
from financeiro.selectors import lancamentos_ativos, saldo_do_periodo

from .csvutil import resposta_csv


def _mes(request):
    try:
        return datetime.strptime(request.GET.get("mes", ""), "%Y-%m").date()
    except ValueError:
        return date.today().replace(day=1)


def _limites(inicio):
    prox = date(inicio.year + (inicio.month == 12), inicio.month % 12 + 1, 1)
    return inicio, prox


def resumo(request):
    inicio, prox = _limites(_mes(request))
    qs = lancamentos_ativos(inicio).filter(data__lt=prox)
    contexto = {"mes": inicio, "mes_valor": inicio.strftime("%Y-%m"), "saldo": saldo_do_periodo(qs)}
    if request.GET.get("formato") == "csv":
        s = contexto["saldo"]
        return resposta_csv(
            f"resumo-{contexto['mes_valor']}.csv", ["Mês", "Receitas", "Despesas", "Resultado"],
            [[contexto["mes_valor"], s["receitas"], s["despesas"], s["resultado"]]],
        )
    return render(request, "relatorios/resumo.html", contexto)


def estoque_atual(request):
    produtos = produtos_com_saldo(somente_ativos=True)
    total = sum((p.valor_em_estoque for p in produtos), Decimal("0"))
    if request.GET.get("formato") == "csv":
        return resposta_csv(
            "estoque-atual.csv", ["Produto", "Código", "Unidade", "Saldo", "Custo", "Valor em estoque"],
            [[p.nome, p.codigo or "", p.unidade, p.saldo, p.preco_custo, p.valor_em_estoque] for p in produtos],
        )
    return render(request, "relatorios/estoque.html", {
        "produtos": produtos, "total": total,
        "abaixo": [p for p in produtos if p.abaixo_do_minimo],
    })