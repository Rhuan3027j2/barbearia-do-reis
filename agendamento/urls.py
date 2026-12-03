from django.urls import path
from . import views

app_name = "agendamento"

urlpatterns = [
    path("", views.home, name="home"),
    path("agendar/", views.agendar, name="agendar"),
    path("api/horarios-disponiveis/", views.api_horarios_disponiveis, name="api_horarios"),
    path("agendamento/<str:codigo>/", views.confirmacao, name="confirmacao"),
    path("agendamento/<str:codigo>/cancelar/", views.cancelar_cliente, name="cancelar_cliente"),
    path("consultar/", views.consultar_agendamento, name="consultar"),

    path("painel/login/", views.PainelLoginView.as_view(), name="login"),
    path("painel/logout/", views.PainelLogoutView.as_view(), name="logout"),

    path("painel/", views.painel_dashboard, name="painel_dashboard"),
    path(
        "painel/agendamento/<int:agendamento_id>/<str:novo_status>/",
        views.painel_alterar_status,
        name="painel_alterar_status",
    ),
    path("painel/servicos/", views.painel_servicos, name="painel_servicos"),
    path("painel/barbeiros/", views.painel_barbeiros, name="painel_barbeiros"),
    path("painel/bloqueios/", views.painel_bloqueios, name="painel_bloqueios"),
    path(
        "painel/bloqueios/<int:bloqueio_id>/remover/",
        views.painel_remover_bloqueio,
        name="painel_remover_bloqueio",
    ),
]
