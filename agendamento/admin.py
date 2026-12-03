from django.contrib import admin
from .models import Agendamento, Barbeiro, BloqueioHorario, HorarioFuncionamento, Servico


@admin.register(Servico)
class ServicoAdmin(admin.ModelAdmin):
    list_display = ("nome", "categoria", "barbeiro_exclusivo", "duracao_minutos", "preco", "preco_a_partir", "mais_agendado", "ativo", "ordem")
    list_filter = ("categoria", "ativo", "mais_agendado", "barbeiro_exclusivo")
    search_fields = ("nome", "descricao")
    list_editable = ("preco", "ativo", "ordem")


@admin.register(Barbeiro)
class BarbeiroAdmin(admin.ModelAdmin):
    list_display = ("nome", "especialidade", "ordem", "ativo")
    list_filter = ("ativo",)
    search_fields = ("nome", "especialidade")


@admin.register(HorarioFuncionamento)
class HorarioFuncionamentoAdmin(admin.ModelAdmin):
    list_display = ("dia_semana", "aberto", "hora_abertura", "hora_fechamento", "intervalo_inicio", "intervalo_fim")
    list_editable = ("aberto", "hora_abertura", "hora_fechamento")


@admin.register(BloqueioHorario)
class BloqueioHorarioAdmin(admin.ModelAdmin):
    list_display = ("data", "barbeiro", "dia_inteiro", "hora_inicio", "hora_fim", "motivo")
    list_filter = ("data", "barbeiro", "dia_inteiro")


@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
    list_display = ("codigo", "cliente_nome", "cliente_whatsapp", "servico", "barbeiro", "data", "hora_inicio", "status", "valor_cobrado")
    list_filter = ("status", "data", "barbeiro", "servico")
    search_fields = ("codigo", "cliente_nome", "cliente_whatsapp")
    readonly_fields = ("codigo", "cliente_whatsapp_limpo", "criado_em")
