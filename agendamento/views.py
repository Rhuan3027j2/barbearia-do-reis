import json
import re
from datetime import datetime, timedelta
from urllib.parse import quote

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.db import transaction
from django.db.models import Count, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .forms import BarbeiroForm, BloqueioHorarioForm, ServicoForm
from .models import Agendamento, Barbeiro, BloqueioHorario, HorarioFuncionamento, Servico
from .services import (
    escolher_melhor_barbeiro_disponivel,
    obter_horarios_disponiveis,
    proxima_data_aberta,
)


def _agrupar_servicos_por_categoria(servicos_qs):
    mapa_nomes = dict(Servico.CATEGORIAS)
    grupos = []
    for chave, label in Servico.CATEGORIAS:
        itens = [s for s in servicos_qs if s.categoria == chave]
        if itens:
            grupos.append({"slug": chave, "nome": label, "itens": itens})
    return grupos


# ==============================================================================
# PÁGINAS PÚBLICAS (CLIENTE)
# ==============================================================================
def home(request):
    servicos = list(Servico.objects.select_related("barbeiro_exclusivo").filter(ativo=True))
    mais_agendados = [s for s in servicos if s.mais_agendado]
    categorias_agrupadas = _agrupar_servicos_por_categoria(servicos)
    barbeiros = Barbeiro.objects.filter(ativo=True)
    horarios = HorarioFuncionamento.objects.all()
    return render(
        request,
        "agendamento/home.html",
        {
            "servicos": servicos,
            "mais_agendados": mais_agendados,
            "categorias_agrupadas": categorias_agrupadas,
            "barbeiros": barbeiros,
            "horarios": horarios,
        },
    )


def agendar(request):
    servicos = list(Servico.objects.select_related("barbeiro_exclusivo").filter(ativo=True))
    categorias_agrupadas = _agrupar_servicos_por_categoria(servicos)
    barbeiros = Barbeiro.objects.filter(ativo=True)
    servico_pre_selecionado = request.GET.get("servico", "")
    data_padrao = proxima_data_aberta().strftime("%Y-%m-%d")

    if request.method == "POST":
        servico_id = request.POST.get("servico_id")
        barbeiro_id = request.POST.get("barbeiro_id", "qualquer")
        data_str = request.POST.get("data")
        hora_str = request.POST.get("hora")
        cliente_nome = (request.POST.get("cliente_nome") or "").strip()
        cliente_whatsapp = (request.POST.get("cliente_whatsapp") or "").strip()
        observacoes = (request.POST.get("observacoes") or "").strip()

        digitos_whats = re.sub(r"\D", "", cliente_whatsapp)
        if not all([servico_id, data_str, hora_str, cliente_nome]) or len(digitos_whats) < 10:
            messages.error(
                request,
                "Preencha todos os passos corretamente (incluindo seu nome e WhatsApp com DDD).",
            )
            return render(
                request,
                "agendamento/agendar.html",
                {
                    "servicos": servicos,
                    "categorias_agrupadas": categorias_agrupadas,
                    "barbeiros": barbeiros,
                    "servico_pre_selecionado": servico_id or servico_pre_selecionado,
                    "data_padrao": data_str or data_padrao,
                },
            )

        try:
            servico = Servico.objects.select_related("barbeiro_exclusivo").get(id=servico_id, ativo=True)
            data_alvo = datetime.strptime(data_str, "%Y-%m-%d").date()
            hora_inicio = datetime.strptime(hora_str, "%H:%M").time()
        except (Servico.DoesNotExist, ValueError):
            messages.error(request, "Dados de serviço, data ou horário inválidos.")
            return redirect("agendamento:agendar")

        # Se o serviço pertence a um barbeiro específico, garante esse profissional
        if servico.barbeiro_exclusivo_id:
            barbeiro_escolhido = servico.barbeiro_exclusivo
        elif barbeiro_id and barbeiro_id != "qualquer":
            barbeiro_escolhido = get_object_or_404(Barbeiro, id=barbeiro_id, ativo=True)
        else:
            barbeiro_escolhido = None

        with transaction.atomic():
            resultado = obter_horarios_disponiveis(data_alvo, servico, barbeiro_escolhido)
            slot_encontrado = next(
                (s for s in resultado["slots"] if s["hora"] == hora_str),
                None,
            )

            if not slot_encontrado:
                messages.warning(
                    request,
                    "Ops! Esse horário acabou de ser preenchido. Escolha outro horário disponível.",
                )
                return redirect("agendamento:agendar")

            if barbeiro_escolhido is None:
                barbeiro_final = escolher_melhor_barbeiro_disponivel(
                    data_alvo, slot_encontrado["barbeiros_ids"]
                )
            else:
                barbeiro_final = barbeiro_escolhido

            dt_ini = datetime.combine(data_alvo, hora_inicio)
            dur = max(int(servico.duracao_minutos or 1), 1)
            hora_fim = (dt_ini + timedelta(minutes=dur)).time()

            agendamento = Agendamento.objects.create(
                cliente_nome=cliente_nome,
                cliente_whatsapp=cliente_whatsapp,
                servico=servico,
                barbeiro=barbeiro_final,
                data=data_alvo,
                hora_inicio=hora_inicio,
                hora_fim=hora_fim,
                valor_cobrado=servico.preco,
                status="pendente",
                observacoes=observacoes,
            )

        return redirect("agendamento:confirmacao", codigo=agendamento.codigo)

    return render(
        request,
        "agendamento/agendar.html",
        {
            "servicos": servicos,
            "categorias_agrupadas": categorias_agrupadas,
            "barbeiros": barbeiros,
            "servico_pre_selecionado": servico_pre_selecionado,
            "data_padrao": data_padrao,
        },
    )


@require_GET
def api_horarios_disponiveis(request):
    servico_id = request.GET.get("servico")
    barbeiro_id = request.GET.get("barbeiro", "qualquer")
    data_str = request.GET.get("data")

    if not servico_id or not data_str:
        return JsonResponse({"slots": [], "mensagem": "Selecione serviço e data."}, status=400)

    try:
        servico = Servico.objects.select_related("barbeiro_exclusivo").get(id=servico_id, ativo=True)
        data_alvo = datetime.strptime(data_str, "%Y-%m-%d").date()
    except (Servico.DoesNotExist, ValueError):
        return JsonResponse({"slots": [], "mensagem": "Parâmetros inválidos."}, status=400)

    barbeiro = None
    if servico.barbeiro_exclusivo_id:
        barbeiro = servico.barbeiro_exclusivo
    elif barbeiro_id and barbeiro_id != "qualquer":
        try:
            barbeiro = Barbeiro.objects.get(id=barbeiro_id, ativo=True)
        except Barbeiro.DoesNotExist:
            return JsonResponse({"slots": [], "mensagem": "Profissional não encontrado."}, status=404)

    resultado = obter_horarios_disponiveis(data_alvo, servico, barbeiro)
    return JsonResponse(resultado)


def confirmacao(request, codigo):
    agendamento = get_object_or_404(
        Agendamento.objects.select_related("servico", "barbeiro"),
        codigo=codigo,
    )

    texto_whats = (
        f"Olá, Barbearia do Reis! Acabei de fazer um agendamento pelo site.%0A"
        f"*Código:* {agendamento.codigo}%0A"
        f"*Cliente:* {agendamento.cliente_nome}%0A"
        f"*Serviço:* {agendamento.servico.nome}%0A"
        f"*Profissional:* {agendamento.barbeiro.nome}%0A"
        f"*Data:* {agendamento.data.strftime('%d/%m/%Y')} às {agendamento.hora_inicio.strftime('%H:%M')}"
    )
    wa_barbearia = f"https://wa.me/{settings.BARBEARIA_CONFIG['WHATSAPP_NUMERO']}?text={texto_whats}"

    dt_ini_fmt = datetime.combine(agendamento.data, agendamento.hora_inicio).strftime("%Y%m%dT%H%M00")
    dt_fim_fmt = datetime.combine(agendamento.data, agendamento.hora_fim).strftime("%Y%m%dT%H%M00")
    gcal_title = quote(f"{agendamento.servico.nome} — Barbearia do Reis")
    gcal_details = quote(f"Código: {agendamento.codigo} | Profissional: {agendamento.barbeiro.nome}")
    gcal_location = quote(settings.BARBEARIA_CONFIG["ENDERECO"])
    google_calendar_url = (
        f"https://calendar.google.com/calendar/render?action=TEMPLATE"
        f"&text={gcal_title}&dates={dt_ini_fmt}/{dt_fim_fmt}"
        f"&details={gcal_details}&location={gcal_location}"
    )

    return render(
        request,
        "agendamento/confirmacao.html",
        {
            "agendamento": agendamento,
            "wa_barbearia": wa_barbearia,
            "google_calendar_url": google_calendar_url,
        },
    )


def consultar_agendamento(request):
    termo = (request.GET.get("q") or "").strip()
    resultados = []
    buscou = False

    if termo:
        buscou = True
        digitos = re.sub(r"\D", "", termo)
        if termo.upper().startswith("REIS-"):
            resultados = list(
                Agendamento.objects.select_related("servico", "barbeiro").filter(codigo__iexact=termo)
            )
        elif len(digitos) >= 8:
            resultados = list(
                Agendamento.objects.select_related("servico", "barbeiro")
                .filter(cliente_whatsapp_limpo__endswith=digitos[-8:])
                .order_by("-data", "-hora_inicio")[:10]
            )
        else:
            resultados = list(
                Agendamento.objects.select_related("servico", "barbeiro")
                .filter(codigo__icontains=termo)
                .order_by("-data", "-hora_inicio")[:10]
            )

    return render(
        request,
        "agendamento/consultar.html",
        {"termo": termo, "resultados": resultados, "buscou": buscou},
    )


@require_POST
def cancelar_cliente(request, codigo):
    agendamento = get_object_or_404(Agendamento, codigo=codigo)
    if agendamento.status in ("pendente", "confirmado"):
        agendamento.status = "cancelado"
        agendamento.save(update_fields=["status"])
        messages.success(request, f"Agendamento {agendamento.codigo} cancelado com sucesso.")
    else:
        messages.info(request, "Este agendamento não pode mais ser cancelado.")
    return redirect("agendamento:confirmacao", codigo=agendamento.codigo)


# ==============================================================================
# AUTENTICAÇÃO E PAINEL GERENCIAL
# ==============================================================================
class PainelLoginView(LoginView):
    template_name = "agendamento/login.html"
    redirect_authenticated_user = True


class PainelLogoutView(LogoutView):
    next_page = "agendamento:home"


@login_required
def painel_dashboard(request):
    hoje = timezone.localdate()
    data_filtro_str = request.GET.get("data") or hoje.strftime("%Y-%m-%d")
    barbeiro_filtro = request.GET.get("barbeiro") or ""
    status_filtro = request.GET.get("status") or ""

    try:
        data_filtro = datetime.strptime(data_filtro_str, "%Y-%m-%d").date()
    except ValueError:
        data_filtro = hoje
        data_filtro_str = hoje.strftime("%Y-%m-%d")

    agenda_qs = Agendamento.objects.select_related("servico", "barbeiro").filter(data=data_filtro)
    if barbeiro_filtro:
        agenda_qs = agenda_qs.filter(barbeiro_id=barbeiro_filtro)
    if status_filtro:
        agenda_qs = agenda_qs.filter(status=status_filtro)

    ativos_dia = Agendamento.objects.filter(data=data_filtro).exclude(status="cancelado")
    total_hoje = ativos_dia.count()
    pendentes_hoje = ativos_dia.filter(status="pendente").count()
    faturamento_dia = ativos_dia.aggregate(total=Sum("valor_cobrado"))["total"] or 0

    inicio_mes = hoje.replace(day=1)
    ativos_mes = Agendamento.objects.filter(data__gte=inicio_mes).exclude(status="cancelado")
    faturamento_mes = ativos_mes.aggregate(total=Sum("valor_cobrado"))["total"] or 0
    servico_top = (
        ativos_mes.values("servico__nome")
        .annotate(qtd=Count("id"))
        .order_by("-qtd")
        .first()
    )

    labels_7d = []
    faturamento_7d = []
    qtd_7d = []
    for i in range(6, -1, -1):
        dia = hoje - timedelta(days=i)
        qs_dia = Agendamento.objects.filter(data=dia).exclude(status="cancelado")
        labels_7d.append(dia.strftime("%d/%m"))
        faturamento_7d.append(float(qs_dia.aggregate(total=Sum("valor_cobrado"))["total"] or 0))
        qtd_7d.append(qs_dia.count())

    servicos_chart = list(
        ativos_mes.values("servico__nome").annotate(qtd=Count("id")).order_by("-qtd")[:5]
    )

    context = {
        "agenda": agenda_qs,
        "barbeiros": Barbeiro.objects.all(),
        "data_filtro": data_filtro,
        "data_filtro_str": data_filtro_str,
        "barbeiro_filtro": barbeiro_filtro,
        "status_filtro": status_filtro,
        "total_hoje": total_hoje,
        "pendentes_hoje": pendentes_hoje,
        "faturamento_dia": faturamento_dia,
        "faturamento_mes": faturamento_mes,
        "servico_top": servico_top["servico__nome"] if servico_top else "—",
        "chart_labels_json": json.dumps(labels_7d),
        "chart_faturamento_json": json.dumps(faturamento_7d),
        "chart_qtd_json": json.dumps(qtd_7d),
        "servicos_labels_json": json.dumps([s["servico__nome"] for s in servicos_chart]),
        "servicos_qtd_json": json.dumps([s["qtd"] for s in servicos_chart]),
    }
    return render(request, "agendamento/painel/dashboard.html", context)


@login_required
@require_POST
def painel_alterar_status(request, agendamento_id, novo_status):
    agendamento = get_object_or_404(Agendamento, id=agendamento_id)
    if novo_status in ("pendente", "confirmado", "concluido", "cancelado"):
        agendamento.status = novo_status
        agendamento.save(update_fields=["status"])
        messages.success(
            request,
            f"Agendamento {agendamento.codigo} atualizado para '{agendamento.get_status_display()}'.",
        )
    data_retorno = request.POST.get("data_retorno") or agendamento.data.strftime("%Y-%m-%d")
    return redirect(f"/painel/?data={data_retorno}")


@login_required
def painel_servicos(request):
    edit_id = request.GET.get("editar")
    instancia = get_object_or_404(Servico, id=edit_id) if edit_id else None

    if request.method == "POST":
        servico_id = request.POST.get("servico_id")
        alvo = get_object_or_404(Servico, id=servico_id) if servico_id else None
        form = ServicoForm(request.POST, instance=alvo)
        if form.is_valid():
            form.save()
            messages.success(request, "Serviço salvo com sucesso!")
            return redirect("agendamento:painel_servicos")
    else:
        form = ServicoForm(instance=instancia)

    return render(
        request,
        "agendamento/painel/servicos.html",
        {
            "servicos": Servico.objects.select_related("barbeiro_exclusivo").all(),
            "form": form,
            "editando": instancia,
        },
    )


@login_required
def painel_barbeiros(request):
    edit_id = request.GET.get("editar")
    instancia = get_object_or_404(Barbeiro, id=edit_id) if edit_id else None

    if request.method == "POST":
        barbeiro_id = request.POST.get("barbeiro_id")
        alvo = get_object_or_404(Barbeiro, id=barbeiro_id) if barbeiro_id else None
        form = BarbeiroForm(request.POST, instance=alvo)
        if form.is_valid():
            form.save()
            messages.success(request, "Profissional salvo com sucesso!")
            return redirect("agendamento:painel_barbeiros")
    else:
        form = BarbeiroForm(instance=instancia)

    return render(
        request,
        "agendamento/painel/barbeiros.html",
        {
            "barbeiros": Barbeiro.objects.all(),
            "form": form,
            "editando": instancia,
        },
    )


@login_required
def painel_bloqueios(request):
    if request.method == "POST":
        form = BloqueioHorarioForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Bloqueio registrado! Os horários já foram removidos da agenda pública.")
            return redirect("agendamento:painel_bloqueios")
    else:
        form = BloqueioHorarioForm(initial={"data": timezone.localdate()})

    bloqueios = BloqueioHorario.objects.select_related("barbeiro").filter(
        data__gte=timezone.localdate() - timedelta(days=7)
    )
    return render(
        request,
        "agendamento/painel/bloqueios.html",
        {"form": form, "bloqueios": bloqueios},
    )


@login_required
@require_POST
def painel_remover_bloqueio(request, bloqueio_id):
    bloqueio = get_object_or_404(BloqueioHorario, id=bloqueio_id)
    bloqueio.delete()
    messages.success(request, "Bloqueio removido com sucesso.")
    return redirect("agendamento:painel_bloqueios")
