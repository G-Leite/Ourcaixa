from django import forms

from .models import Produto


class ProdutoForm(forms.ModelForm):
    class Meta:
        model = Produto
        fields = ["nome", "codigo", "unidade", "preco_custo", "preco_venda", "estoque_minimo"]

    def clean_codigo(self):
        # Código vazio vira None: vários NULL são permitidos, vários "" repetidos violariam o unique
        return self.cleaned_data["codigo"] or None