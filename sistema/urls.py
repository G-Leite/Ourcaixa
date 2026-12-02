from django.urls import path

from . import views

app_name = "sistema"
urlpatterns = [
    path("ping/", views.ping, name="ping"),
    path("backup/", views.pagina_backup, name="backup"),
    path("backup/exportar/", views.exportar, name="exportar"),
    path("backup/importar/", views.importar, name="importar"),
]