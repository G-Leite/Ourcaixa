from django.db import models
from django.utils import timezone


class Movimentacao(models.Model):
    class Tipo(models.TextChoices):
        ENTRADA = "E", "Entrada (compra)"
        SAIDA = "S", "Saída (venda)"

    produto = models.ForeignKey("catalogo.Produto", on_delete=models.PROTECT, related_name="movimentacoes")
    tipo = models.CharField("tipo", max_length=1, choices=Tipo.choices)
    quantidade = models.DecimalField("quantidade", max_digits=12, decimal_places=3)
    valor_unitario = models.DecimalField("valor unitário", max_digits=12, decimal_places=2)
    data = models.DateTimeField("data", default=timezone.now)
    observacao = models.CharField("observação", max_length=200, blank=True)
    cancelada = models.BooleanField(default=False)

    class Meta:
        ordering = ["-data", "-id"]
        verbose_name_plural = "movimentações"

    @property
    def total(self):
        return self.quantidade * self.valor_unitario
