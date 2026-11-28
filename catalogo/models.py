from django.db import models


class Produto(models.Model):
    class Unidade(models.TextChoices):
        UNIDADE = "UN", "Unidade (UN)"
        QUILO = "KG", "Quilo (KG)"
        LITRO = "LT", "Litro (LT)"

    nome = models.CharField("nome", max_length=120)
    codigo = models.CharField("código", max_length=40, unique=True, null=True, blank=True)
    unidade = models.CharField("unidade", max_length=2, choices=Unidade.choices, default=Unidade.UNIDADE)
    preco_custo = models.DecimalField("preço de custo", max_digits=12, decimal_places=2, default=0)
    preco_venda = models.DecimalField("preço de venda", max_digits=12, decimal_places=2, default=0)
    estoque_minimo = models.DecimalField(
        "estoque mínimo", max_digits=12, decimal_places=3, null=True, blank=True
    )
    ativo = models.BooleanField("ativo", default=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome
