import tempfile
from pathlib import Path

from django.contrib import messages
from django.http import FileResponse, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from . import backup, heartbeat

LIMITE_BACKUP = 200 * 1024 * 1024


@csrf_exempt  # só atualiza um relógio; não altera dados
@require_POST
def ping(request):
    heartbeat.registrar()
    return HttpResponse(status=204)


def pagina_backup(request):
    return render(request, "sistema/backup.html")


def exportar(request):
    arquivo = backup.exportar()
    return FileResponse(open(arquivo, "rb"), as_attachment=True, filename=arquivo.name)


@require_POST
def importar(request):
    enviado = request.FILES.get("arquivo")
    if not enviado or enviado.size > LIMITE_BACKUP:
        messages.error(request, "Envie um arquivo de backup válido.")
        return redirect("sistema:backup")
    with tempfile.TemporaryDirectory() as pasta:
        temporario = Path(pasta) / "enviado.sqlite3"
        with open(temporario, "wb") as f:
            for parte in enviado.chunks():
                f.write(parte)
        try:
            backup.importar(temporario)
        except backup.BackupInvalido as erro:
            messages.error(request, str(erro))
            return redirect("sistema:backup")
    messages.success(request, "Backup restaurado com sucesso.")
    return redirect("relatorios:resumo")

