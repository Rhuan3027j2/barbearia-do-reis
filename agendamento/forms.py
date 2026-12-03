from django import forms
from .models import Barbeiro, BloqueioHorario, Servico


class ServicoForm(forms.ModelForm):
    class Meta:
        model = Servico
        fields = [
            "nome",
            "categoria",
            "barbeiro_exclusivo",
            "descricao",
            "duracao_minutos",
            "preco",
            "preco_a_partir",
            "mais_agendado",
            "ativo",
            "ordem",
        ]
        widgets = {
            "nome": forms.TextInput(attrs={"class": "form-control dark-input", "placeholder": "Ex.: Corte com o Reis"}),
            "categoria": forms.Select(attrs={"class": "form-select dark-input"}),
            "barbeiro_exclusivo": forms.Select(attrs={"class": "form-select dark-input"}),
            "descricao": forms.Textarea(attrs={"class": "form-control dark-input", "rows": 2, "placeholder": "Detalhes do serviço..."}),
            "duracao_minutos": forms.NumberInput(attrs={"class": "form-control dark-input", "min": 1, "step": 1}),
            "preco": forms.NumberInput(attrs={"class": "form-control dark-input", "step": "0.01", "min": "0"}),
            "ordem": forms.NumberInput(attrs={"class": "form-control dark-input", "min": 0}),
            "preco_a_partir": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "mais_agendado": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "ativo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class BarbeiroForm(forms.ModelForm):
    class Meta:
        model = Barbeiro
        fields = ["nome", "especialidade", "bio_curta", "ordem", "ativo"]
        widgets = {
            "nome": forms.TextInput(attrs={"class": "form-control dark-input", "placeholder": "Nome do profissional"}),
            "especialidade": forms.TextInput(attrs={"class": "form-control dark-input", "placeholder": "Ex.: Corte, Visagismo e Barba com Ozônio"}),
            "bio_curta": forms.TextInput(attrs={"class": "form-control dark-input", "placeholder": "Frase breve de apresentação"}),
            "ordem": forms.NumberInput(attrs={"class": "form-control dark-input", "min": 0}),
            "ativo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class BloqueioHorarioForm(forms.ModelForm):
    class Meta:
        model = BloqueioHorario
        fields = ["barbeiro", "data", "dia_inteiro", "hora_inicio", "hora_fim", "motivo"]
        widgets = {
            "barbeiro": forms.Select(attrs={"class": "form-select dark-input"}),
            "data": forms.DateInput(attrs={"class": "form-control dark-input", "type": "date"}),
            "dia_inteiro": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "hora_inicio": forms.TimeInput(attrs={"class": "form-control dark-input", "type": "time"}),
            "hora_fim": forms.TimeInput(attrs={"class": "form-control dark-input", "type": "time"}),
            "motivo": forms.TextInput(attrs={"class": "form-control dark-input", "placeholder": "Ex.: Almoço, Feriado, Folga"}),
        }

    def clean(self):
        cleaned = super().clean()
        dia_inteiro = cleaned.get("dia_inteiro")
        hora_inicio = cleaned.get("hora_inicio")
        hora_fim = cleaned.get("hora_fim")

        if not dia_inteiro:
            if not hora_inicio or not hora_fim:
                raise forms.ValidationError(
                    "Informe hora de início e fim, ou marque a opção 'Bloquear o dia inteiro'."
                )
            if hora_fim <= hora_inicio:
                raise forms.ValidationError("A hora de término deve ser maior que a hora de início.")
        return cleaned
