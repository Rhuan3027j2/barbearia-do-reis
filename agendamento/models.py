import random
import re
import string
from datetime import datetime, timedelta

from django.db import models


class Barbeiro(models.Model):
    nome = models.CharField("Nome do profissional", max_length=100)
    especialidade = models.CharField("Especialidade", max_length=160)
    bio_curta = models.CharField("Apresentação curta", max_length=240, blank=True)
    ativo = models.BooleanField("Ativo", default=True)
    ordem = models.PositiveIntegerField("Ordem", default=0)

    class Meta:
        verbose_name = "Profissional"
        verbose_name_plural = "Profissionais"
        ordering = ["ordem", "nome"]

    @property
    def iniciais(self):
        partes = [p for p in self.nome.strip().split() if p]
        if not partes:
            return "BR"
        if len(partes) == 1:
            return partes[0][:2].upper()
        return (partes[0][0] + partes[-1][0]).upper()

    def __str__(self):
        return self.nome


class Servico(models.Model):
    CATEGORIAS = [
        ("cabelo", "Cabelo"),
        ("barba", "Barba"),
        ("corte_barba", "Corte + Barba"),
        ("estetica_facial", "Estética Facial"),
        ("corte_barba_toalha", "Corte+Barba com Toalha Quente"),
        ("selagem", "Selagem"),
        ("sobrancelha", "Sobrancelha"),
    ]

    nome = models.CharField("Nome do serviço", max_length=140)
    categoria = models.CharField("Categoria", max_length=30, choices=CATEGORIAS, default="cabelo")
    descricao = models.TextField("Descrição", blank=True)
    duracao_minutos = models.PositiveIntegerField("Duração (minutos)", default=30)
    preco = models.DecimalField("Preço (R$)", max_digits=8, decimal_places=2)
    preco_a_partir = models.BooleanField("Exibir 'A partir de'", default=False)
    barbeiro_exclusivo = models.ForeignKey(
        Barbeiro,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="servicos_exclusivos",
        verbose_name="Profissional exclusivo (opcional)",
    )
    mais_agendado = models.BooleanField("Exibir em 'Mais agendados'", default=False)
    ativo = models.BooleanField("Ativo", default=True)
    ordem = models.PositiveIntegerField("Ordem de exibição", default=0)

    class Meta:
        verbose_name = "Serviço"
        verbose_name_plural = "Serviços"
        ordering = ["ordem", "nome"]

    @property
    def duracao_formatada(self):
        minutos = int(self.duracao_minutos or 0)
        horas, resto = divmod(minutos, 60)
        if horas and resto:
            return f"{horas}h {resto}min"
        if horas:
            return f"{horas}h"
        return f"{resto}min"

    @property
    def preco_formatado(self):
        valor = f"R$ {self.preco:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"A partir de {valor}" if self.preco_a_partir else valor

    def __str__(self):
        return f"{self.nome} ({self.duracao_formatada} - {self.preco_formatado})"


class HorarioFuncionamento(models.Model):
    DIAS_SEMANA = [
        (0, "Segunda-feira"),
        (1, "Terça-feira"),
        (2, "Quarta-feira"),
        (3, "Quinta-feira"),
        (4, "Sexta-feira"),
        (5, "Sábado"),
        (6, "Domingo"),
    ]

    dia_semana = models.IntegerField("Dia da semana", choices=DIAS_SEMANA, unique=True)
    aberto = models.BooleanField("Aberto", default=True)
    hora_abertura = models.TimeField("Abertura", default="09:00")
    hora_fechamento = models.TimeField("Fechamento", default="20:00")
    intervalo_inicio = models.TimeField("Início intervalo (opcional)", null=True, blank=True)
    intervalo_fim = models.TimeField("Fim intervalo (opcional)", null=True, blank=True)

    class Meta:
        verbose_name = "Horário de funcionamento"
        verbose_name_plural = "Horários de funcionamento"
        ordering = ["dia_semana"]

    def __str__(self):
        dia = self.get_dia_semana_display()
        if not self.aberto:
            return f"{dia}: Fechado"
        return f"{dia}: {self.hora_abertura.strftime('%H:%M')} às {self.hora_fechamento.strftime('%H:%M')}"


class BloqueioHorario(models.Model):
    barbeiro = models.ForeignKey(
        Barbeiro,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="bloqueios",
        verbose_name="Profissional (vazio = toda a barbearia)",
    )
    data = models.DateField("Data do bloqueio", db_index=True)
    dia_inteiro = models.BooleanField("Bloquear o dia inteiro", default=False)
    hora_inicio = models.TimeField("Hora início", null=True, blank=True)
    hora_fim = models.TimeField("Hora fim", null=True, blank=True)
    motivo = models.CharField("Motivo", max_length=150, default="Folga / Compromisso")
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Bloqueio de horário"
        verbose_name_plural = "Bloqueios de horários"
        ordering = ["-data", "hora_inicio"]

    def __str__(self):
        alvo = self.barbeiro.nome if self.barbeiro else "Toda a Barbearia"
        periodo = "Dia inteiro" if self.dia_inteiro else f"{self.hora_inicio} - {self.hora_fim}"
        return f"{self.data.strftime('%d/%m/%Y')} ({periodo}) — {alvo}"


class Agendamento(models.Model):
    STATUS_CHOICES = [
        ("pendente", "Pendente"),
        ("confirmado", "Confirmado"),
        ("concluido", "Concluído"),
        ("cancelado", "Cancelado"),
    ]

    codigo = models.CharField("Código", max_length=14, unique=True, editable=False)
    cliente_nome = models.CharField("Nome do cliente", max_length=120)
    cliente_whatsapp = models.CharField("WhatsApp", max_length=20)
    cliente_whatsapp_limpo = models.CharField("WhatsApp (dígitos)", max_length=20, db_index=True, editable=False)
    servico = models.ForeignKey(Servico, on_delete=models.PROTECT, related_name="agendamentos", verbose_name="Serviço")
    barbeiro = models.ForeignKey(Barbeiro, on_delete=models.PROTECT, related_name="agendamentos", verbose_name="Profissional")
    data = models.DateField("Data", db_index=True)
    hora_inicio = models.TimeField("Hora início")
    hora_fim = models.TimeField("Hora término")
    valor_cobrado = models.DecimalField("Valor (R$)", max_digits=8, decimal_places=2)
    status = models.CharField("Status", max_length=15, choices=STATUS_CHOICES, default="pendente")
    observacoes = models.TextField("Observações", blank=True)
    criado_em = models.DateTimeField("Criado em", auto_now_add=True)

    class Meta:
        verbose_name = "Agendamento"
        verbose_name_plural = "Agendamentos"
        ordering = ["data", "hora_inicio"]

    def _gerar_codigo_unico(self):
        while True:
            sufixo = "".join(random.choices(string.digits, k=4))
            codigo = f"REIS-{sufixo}"
            if not Agendamento.objects.filter(codigo=codigo).exists():
                return codigo

    def save(self, *args, **kwargs):
        if not self.codigo:
            self.codigo = self._gerar_codigo_unico()
        self.cliente_whatsapp_limpo = re.sub(r"\D", "", self.cliente_whatsapp or "")
        if self.servico_id and not self.valor_cobrado:
            self.valor_cobrado = self.servico.preco
        if self.servico_id and self.hora_inicio and not self.hora_fim:
            dt_ini = datetime.combine(self.data, self.hora_inicio)
            dur = max(int(self.servico.duracao_minutos or 1), 1)
            self.hora_fim = (dt_ini + timedelta(minutes=dur)).time()
        super().save(*args, **kwargs)

    @property
    def whatsapp_internacional(self):
        digitos = self.cliente_whatsapp_limpo
        if not digitos:
            return ""
        return digitos if digitos.startswith("55") else f"55{digitos}"

    def __str__(self):
        return f"{self.codigo} • {self.cliente_nome} ({self.data.strftime('%d/%m')} às {self.hora_inicio.strftime('%H:%M')})"
