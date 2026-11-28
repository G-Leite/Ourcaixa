from django.shortcuts import redirect
from django.urls import include, path

urlpatterns = [
    path("", lambda request: redirect("relatorios:resumo")),
    path("produtos/", include("catalogo.urls")),
    path("movimentacoes/", include("estoque.urls")),
    path("financeiro/", include("financeiro.urls")),
    path("relatorios/", include("relatorios.urls")),
    path("sistema/", include("sistema.urls")),
]