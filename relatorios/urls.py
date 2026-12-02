from django.urls import path

from . import views

app_name = "relatorios"
urlpatterns = [
    path("", views.resumo, name="resumo"),
    path("estoque/", views.estoque_atual, name="estoque"),
]