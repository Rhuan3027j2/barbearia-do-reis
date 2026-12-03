from datetime import datetime, timedelta

from django.db.models import Count, Q
from django.utils import timezone

from .models import Agendamento, Barbeiro, BloqueioHorario, HorarioFuncionamento

PASSO_AGENDA_MINUTOS = 30
ANTECEDENCIA_MINIMA_MINUTOS = 15


def intervalos_se_sobrepoem(ini_a, fim_a, ini_b, fim_b):
    return ini_a < fim_b and fim_a > ini_b


def obter_horarios_disponiveis(data_alvo, servico, barbeiro=None):
    hoje = timezone.localdate()
    agora = timezone.localtime()

    if data_alvo < hoje:
        return {"slots": [], "mensagem": "Escolha uma data atual ou futura."}

    expediente = HorarioFuncionamento.objects.filter(dia_semana=data_alvo.weekday()).first()
    if not expediente or not expediente.aberto:
        return {"slots": [], "mensagem": "A barbearia não funciona neste dia da semana."}

    # Se o serviço é exclusivo de um barbeiro (ex.: Corte com o Reis), respeita sempre esse profissional
    if servico.barbeiro_exclusivo_id:
        barbeiro = servico.barbeiro_exclusivo

    if barbeiro is not None:
        barbeiros = [barbeiro] if barbeiro.ativo else []
    else:
        barbeiros = list(Barbeiro.objects.filter(ativo=True))

    if not barbeiros:
        return {"slots": [], "mensagem": "Nenhum profissional disponível no momento."}

    bloqueios_dia = list(
        BloqueioHorario.objects.filter(data=data_alvo).filter(
            Q(barbeiro__isnull=True) | Q(barbeiro__in=barbeiros)
        )
    )

    agendamentos_dia = list(
        Agendamento.objects.filter(
            data=data_alvo,
            barbeiro__in=barbeiros,
        ).exclude(status="cancelado")
    )

    duracao = timedelta(minutes=max(int(servico.duracao_minutos or 1), 1))
    dt_abertura = datetime.combine(data_alvo, expediente.hora_abertura)
    dt_fechamento = datetime.combine(data_alvo, expediente.hora_fechamento)
    limite_hoje = (agora + timedelta(minutes=ANTECEDENCIA_MINIMA_MINUTOS)).replace(tzinfo=None)

    slots_por_hora = {}
    cursor = dt_abertura

    while cursor + duracao <= dt_fechamento:
        cand_ini = cursor.time()
        cand_fim = (cursor + duracao).time()

        if data_alvo == hoje and cursor < limite_hoje:
            cursor += timedelta(minutes=PASSO_AGENDA_MINUTOS)
            continue

        if expediente.intervalo_inicio and expediente.intervalo_fim:
            if intervalos_se_sobrepoem(
                cand_ini, cand_fim, expediente.intervalo_inicio, expediente.intervalo_fim
            ):
                cursor += timedelta(minutes=PASSO_AGENDA_MINUTOS)
                continue

        barbeiros_livres = []
        for barb in barbeiros:
            ocupado = False

            for blq in bloqueios_dia:
                if blq.barbeiro_id is not None and blq.barbeiro_id != barb.id:
                    continue
                if blq.dia_inteiro:
                    ocupado = True
                    break
                if blq.hora_inicio and blq.hora_fim:
                    if intervalos_se_sobrepoem(cand_ini, cand_fim, blq.hora_inicio, blq.hora_fim):
                        ocupado = True
                        break

            if ocupado:
                continue

            for ag in agendamentos_dia:
                if ag.barbeiro_id != barb.id:
                    continue
                if intervalos_se_sobrepoem(cand_ini, cand_fim, ag.hora_inicio, ag.hora_fim):
                    ocupado = True
                    break

            if not ocupado:
                barbeiros_livres.append(barb.id)

        if barbeiros_livres:
            hora_str = cand_ini.strftime("%H:%M")
            slots_por_hora[hora_str] = barbeiros_livres

        cursor += timedelta(minutes=PASSO_AGENDA_MINUTOS)

    slots = [{"hora": h, "barbeiros_ids": ids} for h, ids in sorted(slots_por_hora.items())]
    mensagem = "" if slots else "Todos os horários desta data já estão preenchidos. Tente outro dia."
    return {"slots": slots, "mensagem": mensagem}


def escolher_melhor_barbeiro_disponivel(data_alvo, barbeiros_ids):
    contagens = (
        Barbeiro.objects.filter(id__in=barbeiros_ids, ativo=True)
        .annotate(
            total_dia=Count(
                "agendamentos",
                filter=Q(agendamentos__data=data_alvo) & ~Q(agendamentos__status="cancelado"),
            )
        )
        .order_by("total_dia", "ordem", "nome")
    )
    return contagens.first()


def proxima_data_aberta():
    hoje = timezone.localdate()
    abertos = set(
        HorarioFuncionamento.objects.filter(aberto=True).values_list("dia_semana", flat=True)
    )
    if not abertos:
        return hoje
    for offset in range(7):
        cand = hoje + timedelta(days=offset)
        if cand.weekday() in abertos:
            return cand
    return hoje
