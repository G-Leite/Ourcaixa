from django.urls import path

from . import views

app_name = "financeiro"
urlpatterns = [
    path("", views.lista, name="lista"),
    path("novo/", views.novo, name="novo"),
    path("categorias/", views.categorias, name="categorias"),
]