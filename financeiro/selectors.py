from decimal import Decimal

from django.db.models import Sum

from .models import Lancamento


def lancamentos_ativos(inicio=None, fim=None, categoria=None):
    qs = Lancamento.objects.filter(cancelado=False).select_related("categoria")
    if inicio:
        qs = qs.filter(data__gte=inicio)
    if fim:
        qs = qs.filter(data__lte=fim)
    if categoria:
        qs = qs.filter(categoria_id=categoria)
    return qs


def saldo_do_periodo(qs):
    total = lambda tipo: qs.filter(tipo=tipo).aggregate(t=Sum("valor"))["t"] or Decimal("0")
    receitas, despesas = total("R"), total("D")
    return {"receitas": receitas, "despesas": despesas, "resultado": receitas - despesas}