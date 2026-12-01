from django.shortcuts import render

from datetime import datetime

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalogo.models import Produto

from .forms import MovimentacaoForm
from .models import Movimentacao
from .services import cancelar_movimentacao, registrar_movimentacao


def _data(valor):
    try:
        return datetime.strptime(valor, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def lista(request):
    qs = Movimentacao.objects.select_related("produto")
    inicio, fim = _data(request.GET.get("inicio")), _data(request.GET.get("fim"))
    produto, tipo = request.GET.get("produto") or None, request.GET.get("tipo") or None
    if inicio:
        qs = qs.filter(data__date__gte=inicio)
    if fim:
        qs = qs.filter(data__date__lte=fim)
    if produto:
        qs = qs.filter(produto_id=produto)
    if tipo in ("E", "S"):
        qs = qs.filter(tipo=tipo)
    return render(request, "estoque/lista.html", {
        "movimentacoes": qs[:200], "produtos": Produto.objects.all(),
        "inicio": request.GET.get("inicio", ""), "fim": request.GET.get("fim", ""),
        "produto": produto, "tipo": tipo,
    })


def nova(request):
    form = MovimentacaoForm(request.POST or None, initial={"tipo": request.GET.get("tipo", "S")})
    if form.is_valid():
        _, negativo = registrar_movimentacao(**form.cleaned_data)
        messages.success(request, "Movimentação registrada.")
        if negativo:
            messages.warning(request, "Atenção: o saldo deste produto ficou negativo.")
        return redirect("estoque:lista")
    return render(request, "estoque/form.html", {"form": form})


@require_POST
def cancelar(request, pk):
    cancelar_movimentacao(get_object_or_404(Movimentacao, pk=pk))
    messages.success(request, "Movimentação cancelada.")
    return redirect("estoque:lista")
