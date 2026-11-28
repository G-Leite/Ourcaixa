from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ProdutoForm
from .models import Produto
from .selectors import produtos_com_saldo


def lista(request):
    busca = request.GET.get("q", "").strip()
    return render(request, "catalogo/lista.html", {"produtos": produtos_com_saldo(busca), "busca": busca})


def novo(request):
    form = ProdutoForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Produto cadastrado.")
        return redirect("catalogo:lista")
    return render(request, "form.html", {"form": form, "titulo": "Novo produto"})


def editar(request, pk):
    produto = get_object_or_404(Produto, pk=pk)
    form = ProdutoForm(request.POST or None, instance=produto)
    if form.is_valid():
        form.save()
        messages.success(request, "Produto atualizado.")
        return redirect("catalogo:lista")
    return render(request, "form.html", {"form": form, "titulo": f"Editar {produto.nome}"})


@require_POST
def alternar_ativo(request, pk):
    # Nunca apagamos: só desativamos, para preservar o histórico (RF03)
    produto = get_object_or_404(Produto, pk=pk)
    produto.ativo = not produto.ativo
    produto.save(update_fields=["ativo"])
    messages.success(request, "Produto ativado." if produto.ativo else "Produto desativado.")
    return redirect("catalogo:lista")
