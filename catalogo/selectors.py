from decimal import Decimal

from django.db.models import Case, DecimalField, F, Q, Sum, Value, When
from django.db.models.functions import Coalesce

from .models import Produto

ZERO = Value(Decimal("0"), output_field=DecimalField(max_digits=12, decimal_places=3))


def produtos_com_saldo(busca="", somente_ativos=False):
    """Saldo = entradas - saídas (movimentações não canceladas). Calculado, nunca guardado."""
    nao_cancelada = Q(movimentacoes__cancelada=False)
    entradas = Coalesce(
        Sum("movimentacoes__quantidade", filter=nao_cancelada & Q(movimentacoes__tipo="E")), ZERO
    )
    saidas = Coalesce(
        Sum("movimentacoes__quantidade", filter=nao_cancelada & Q(movimentacoes__tipo="S")), ZERO
    )
    qs = Produto.objects.annotate(saldo=entradas - saidas)
    if somente_ativos:
        qs = qs.filter(ativo=True)
    if busca:
        qs = qs.filter(Q(nome__icontains=busca) | Q(codigo__icontains=busca))
    return qs.annotate(
        valor_em_estoque=F("saldo") * F("preco_custo"),
        abaixo_do_minimo=Case(
            When(estoque_minimo__isnull=False, saldo__lt=F("estoque_minimo"), then=True),
            default=False,
        ),
    )