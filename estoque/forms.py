from django import forms
from django.utils import timezone

from catalogo.models import Produto

from .models import Movimentacao


class MovimentacaoForm(forms.ModelForm):
    class Meta:
        model = Movimentacao
        fields = ["produto", "tipo", "quantidade", "valor_unitario", "data", "observacao"]
        widgets = {
            "data": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["produto"].queryset = Produto.objects.filter(ativo=True)
        self.fields["data"].initial = lambda: timezone.localtime().replace(second=0, microsecond=0)

    def clean_quantidade(self):
        q = self.cleaned_data["quantidade"]
        if q <= 0:
            raise forms.ValidationError("A quantidade deve ser maior que zero.")
        return q

    def clean_valor_unitario(self):
        v = self.cleaned_data["valor_unitario"]
        if v < 0:
            raise forms.ValidationError("O valor não pode ser negativo.")
        return v

    def clean_data(self):
        data = self.cleaned_data["data"]
        if data > timezone.now():
            raise forms.ValidationError("A data não pode ser futura.")
        return data