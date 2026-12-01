"""Escrita de regras de negócio. Views só chamam funções daqui."""
from django.db import transaction

from catalogo.selectors import produtos_com_saldo
from financeiro.models import Lancamento

from .models import Movimentacao


@transaction.atomic
def registrar_movimentacao(*, produto, tipo, quantidade, valor_unitario, data, observacao=""):
    """Cria a movimentação e o lançamento financeiro juntos (RF04-RF07).
    Devolve (movimentacao, ficou_negativo)."""
    mov = Movimentacao.objects.create(
        produto=produto, tipo=tipo, quantidade=quantidade,
        valor_unitario=valor_unitario, data=data, observacao=observacao,
    )
    eh_entrada = tipo == Movimentacao.Tipo.ENTRADA
    Lancamento.objects.create(
        tipo=Lancamento.Tipo.DESPESA if eh_entrada else Lancamento.Tipo.RECEITA,
        descricao=f"{'Compra' if eh_entrada else 'Venda'}: {produto.nome}",
        valor=mov.total,
        data=data.astimezone().date(),
        movimentacao=mov,
    )
    saldo = produtos_com_saldo().get(pk=produto.pk).saldo
    return mov, saldo < 0


@transaction.atomic
def cancelar_movimentacao(mov):
    """Cancela sem apagar: o histórico fica e estoque/financeiro deixam de contá-la (RF08)."""
    if mov.cancelada:
        return
    mov.cancelada = True
    mov.save(update_fields=["cancelada"])
    Lancamento.objects.filter(movimentacao=mov).update(cancelado=True)