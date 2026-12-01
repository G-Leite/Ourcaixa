from django.shortcuts import render

from datetime import date, datetime

from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import CategoriaForm, LancamentoForm
from .models import Categoria
from .selectors import lancamentos_ativos, saldo_do_periodo


def _data(valor):
    try:
        return datetime.strptime(valor, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def lista(request):
    inicio = _data(request.GET.get("inicio")) or date.today().replace(day=1)
    fim = _data(request.GET.get("fim")) or date.today()
    categoria = request.GET.get("categoria") or None
    lancamentos = lancamentos_ativos(inicio, fim, categoria)
    return render(request, "financeiro/lista.html", {
        "lancamentos": lancamentos,
        "saldo": saldo_do_periodo(lancamentos),
        "inicio": inicio, "fim": fim, "categoria": categoria,
        "categorias": Categoria.objects.all(),
    })


def novo(request):
    form = LancamentoForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Lançamento registrado.")
        return redirect("financeiro:lista")
    return render(request, "form.html", {"form": form, "titulo": "Novo lançamento"})


def categorias(request):
    form = CategoriaForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Categoria criada.")
        return redirect("financeiro:categorias")
    return render(request, "financeiro/categorias.html", {"form": form, "categorias": Categoria.objects.all()})
