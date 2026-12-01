from django.db import models

from django.db import models


class Categoria(models.Model):
    nome = models.CharField("nome", max_length=60, unique=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Lancamento(models.Model):
    class Tipo(models.TextChoices):
        RECEITA = "R", "Receita"
        DESPESA = "D", "Despesa"

    tipo = models.CharField("tipo", max_length=1, choices=Tipo.choices)
    descricao = models.CharField("descrição", max_length=160)
    valor = models.DecimalField("valor", max_digits=12, decimal_places=2)
    data = models.DateField("data")
    categoria = models.ForeignKey(Categoria, verbose_name="categoria", null=True, blank=True, on_delete=models.PROTECT)
    # Preenchido quando o lançamento nasce de uma movimentação de estoque
    movimentacao = models.OneToOneField(
        "estoque.Movimentacao", null=True, blank=True, on_delete=models.PROTECT, related_name="lancamento"
    )
    cancelado = models.BooleanField(default=False)

    class Meta:
        ordering = ["-data", "-id"]

    def __str__(self):
        return self.descricao