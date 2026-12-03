"""
Popula o banco de dados com 100% dos 28 serviços, 7 categorias, preços, durações,
descrições e os 4 profissionais reais da Barbearia do Reis (conforme Trinks oficial).
Uso:
  python manage.py seed_barbearia
"""
import random
from datetime import datetime, time, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from agendamento.models import (
    Agendamento,
    Barbeiro,
    BloqueioHorario,
    HorarioFuncionamento,
    Servico,
)


class Command(BaseCommand):
    help = "Popula o banco com todos os 28 serviços e 4 profissionais reais da Barbearia do Reis."

    def handle(self, *args, **options):
        User = get_user_model()
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@barbeariadoreis.local", "reis2026")
            self.stdout.write(self.style.SUCCESS("Superusuário demo criado: admin / reis2026"))

        # ----------------------------------------------------------------------
        # 1. OS 4 PROFISSIONAIS REAIS DA BARBEARIA DO REIS
        # ----------------------------------------------------------------------
        equipe_data = [
            {
                "nome": "Reis",
                "especialidade": "Visagismo, Corte, Barba com Toalha Quente e Micropigmentação",
                "bio_curta": "Fundador e barbeiro titular da Barbearia do Reis. Atendimento premium e consultoria visagista.",
                "ordem": 1,
            },
            {
                "nome": "Eduardo",
                "especialidade": "Corte Masculino, Corte + Barba e Acabamento de Precisão",
                "bio_curta": "Atendimento ágil (30min no corte), degradê limpo e alinhamento completo de barba.",
                "ordem": 2,
            },
            {
                "nome": "Vitor",
                "especialidade": "Corte Masculino, Corte + Barba e Estilos Modernos",
                "bio_curta": "Foco em precisão, acabamento navalhado e atendimento pontual.",
                "ordem": 3,
            },
            {
                "nome": "Luiz",
                "especialidade": "Corte Masculino, Corte + Barba e Detalhamento Completo",
                "bio_curta": "Atendimento dedicado com tempo exclusivo para cada detalhe do corte e da barba.",
                "ordem": 4,
            },
        ]

        barbeiros_map = {}
        for item in equipe_data:
            obj, _ = Barbeiro.objects.update_or_create(nome=item["nome"], defaults=item)
            barbeiros_map[item["nome"]] = obj

        # ----------------------------------------------------------------------
        # 2. TODOS OS 28 SERVIÇOS REAIS EM SUAS 7 CATEGORIAS EXATAS DO TRINKS
        # ----------------------------------------------------------------------
        servicos_data = [
            # === CABELO (10 serviços) ===
            ("Consultoria Visagista", "cabelo", "Incluso retorno de 20 em 20 dias por 2 meses.", 90, "700.00", False, "Reis", False, 1),
            ("Corte + Hidratação", "cabelo", "Corte e Hidratação com ozônio.", 50, "100.00", True, None, False, 2),
            ("Corte + Hidratação com o Reis", "cabelo", "Corte + Hidratação com o Reis.", 60, "140.00", False, "Reis", False, 3),
            ("Corte com Luiz", "cabelo", "Corte com Luiz.", 60, "60.00", False, "Luiz", True, 4),
            ("Corte com o Eduardo", "cabelo", "Corte com o Eduardo.", 30, "60.00", False, "Eduardo", True, 5),
            ("Corte com o Reis", "cabelo", "Corte com o Reis.", 30, "100.00", False, "Reis", True, 6),
            ("Corte com o Vitor", "cabelo", "Corte com o Vitor.", 30, "60.00", False, "Vitor", True, 7),
            ("Hidratação", "cabelo", "Hidratação capilar profissional.", 20, "40.00", False, None, False, 8),
            ("Pezinho", "cabelo", "Acabamento de contorno (pezinho).", 1, "15.00", False, None, False, 9),
            ("Raspagem", "cabelo", "Raspagem completa na máquina.", 30, "30.00", False, None, False, 10),

            # === BARBA (6 serviços) ===
            ("Barba", "barba", "Barba express, barba rápida com um resultado incrível.", 30, "50.00", False, None, False, 11),
            ("Barba com o Reis", "barba", "Barba com o Reis.", 30, "80.00", False, "Reis", False, 12),
            ("Barba Premium", "barba", "Barba com Vaporizador de Ozônio + Limpeza de pele.", 40, "70.00", True, None, False, 13),
            ("Barba Toalha Quente com Reis", "barba", "Barba toalha quente com Reis.", 30, "100.00", False, "Reis", False, 14),
            ("Micropigmentação de Barba", "barba", "Micropigmentação de barba com acabamento natural.", 100, "750.00", False, "Reis", False, 15),
            ("Toalha Quente", "barba", "Toalha quente antes do barbear. Serve para abrir os poros e deixar a pele mais suave após se barbear.", 30, "60.00", False, None, False, 16),

            # === CORTE + BARBA (5 serviços) ===
            ("Corte + Barba com Eduardo", "corte_barba", "Corte + barba com Eduardo.", 60, "100.00", False, "Eduardo", True, 17),
            ("Corte + Barba com o Vitor", "corte_barba", "Corte + barba com o Vitor.", 60, "100.00", False, "Vitor", False, 18),
            ("Corte + Barba com Luiz", "corte_barba", "Corte + barba com Luiz.", 90, "100.00", False, "Luiz", False, 19),
            ("Corte + Barba com o Reis", "corte_barba", "Corte e barba com o Reis.", 60, "180.00", True, "Reis", False, 20),
            ("Corte + Barba com Ozônio", "corte_barba", "Corte + Barba com ozônio.", 60, "130.00", False, None, False, 21),

            # === ESTÉTICA FACIAL (4 serviços) ===
            ("Depilação Nariz + Orelha", "estetica_facial", "Depilação nariz + orelha.", 10, "30.00", False, None, False, 22),
            ("Depilação Nasal", "estetica_facial", "Depilação nasal.", 10, "15.00", False, None, False, 23),
            ("Depilação Orelha", "estetica_facial", "Depilação orelha.", 10, "15.00", False, None, False, 24),
            ("Limpeza de Pele", "estetica_facial", "É um tratamento indicado para remover impurezas da pele e promover a limpeza dos poros.", 30, "50.00", False, None, False, 25),

            # === CORTE+BARBA COM TOALHA QUENTE (1 serviço) ===
            ("Corte+Barba Toalha Quente", "corte_barba_toalha", "Corte+Barba com toalha quente.", 60, "120.00", False, None, False, 26),

            # === SELAGEM (1 serviço) ===
            ("Selagem + Corte de Cabelo", "selagem", "Selagem + Corte de cabelo.", 80, "150.00", True, None, False, 27),

            # === SOBRANCELHA (1 serviço) ===
            ("Sobrancelha", "sobrancelha", "Design e limpeza de sobrancelha.", 1, "10.00", False, None, True, 28),
        ]

        servicos_criados = {}
        for nome, cat, desc, dur, preco, a_partir, barb_nome, mais_ag, ordem in servicos_data:
            obj, _ = Servico.objects.update_or_create(
                nome=nome,
                defaults={
                    "categoria": cat,
                    "descricao": desc,
                    "duracao_minutos": dur,
                    "preco": Decimal(preco),
                    "preco_a_partir": a_partir,
                    "barbeiro_exclusivo": barbeiros_map.get(barb_nome) if barb_nome else None,
                    "mais_agendado": mais_ag,
                    "ativo": True,
                    "ordem": ordem,
                },
            )
            servicos_criados[nome] = obj

        # ----------------------------------------------------------------------
        # 3. HORÁRIO DE FUNCIONAMENTO PADRÃO (editável no Django Admin)
        # ----------------------------------------------------------------------
        horarios_padrao = [
            (0, True, time(9, 0), time(20, 0)),
            (1, True, time(9, 0), time(20, 0)),
            (2, True, time(9, 0), time(20, 0)),
            (3, True, time(9, 0), time(20, 0)),
            (4, True, time(9, 0), time(20, 0)),
            (5, True, time(8, 0), time(18, 0)),
            (6, False, time(9, 0), time(13, 0)),
        ]
        for dia, aberto, ini, fim in horarios_padrao:
            HorarioFuncionamento.objects.get_or_create(
                dia_semana=dia,
                defaults={"aberto": aberto, "hora_abertura": ini, "hora_fechamento": fim},
            )

        # ----------------------------------------------------------------------
        # 4. AGENDA DE DEMONSTRAÇÃO (para os gráficos do Painel abrirem preenchidos)
        # ----------------------------------------------------------------------
        if not Agendamento.objects.exists():
            hoje = timezone.localdate()
            clientes_demo = [
                ("Rafael Oliveira", "(19) 99123-4501"),
                ("Thiago Santos", "(19) 99234-5602"),
                ("Bruno Ferreira", "(19) 99345-6703"),
                ("Diego Almeida", "(19) 99456-7804"),
                ("Matheus Rocha", "(19) 99567-8905"),
                ("Pedro Henrique", "(19) 99678-9006"),
                ("Caio Martins", "(19) 99789-0107"),
                ("Felipe Lima", "(19) 99890-1208"),
            ]
            pool_servicos = [
                ("Corte com o Reis", "Reis"),
                ("Corte com o Eduardo", "Eduardo"),
                ("Corte com o Vitor", "Vitor"),
                ("Corte com Luiz", "Luiz"),
                ("Corte + Barba com Eduardo", "Eduardo"),
                ("Corte + Barba com o Reis", "Reis"),
                ("Barba Premium", "Vitor"),
                ("Corte + Barba com Ozônio", "Eduardo"),
            ]
            horarios_amostra = [time(9, 0), time(10, 30), time(13, 30), time(15, 0), time(16, 30)]

            for delta in range(6, 0, -1):
                dia = hoje - timedelta(days=delta)
                if dia.weekday() == 6:
                    continue
                for idx in range(5):
                    nome_cli, whats_cli = random.choice(clientes_demo)
                    srv_nome, barb_nome = random.choice(pool_servicos)
                    serv = servicos_criados[srv_nome]
                    barb = barbeiros_map[barb_nome]
                    h_ini = horarios_amostra[idx]
                    h_fim = (datetime.combine(dia, h_ini) + timedelta(minutes=serv.duracao_minutos)).time()
                    Agendamento.objects.create(
                        cliente_nome=nome_cli,
                        cliente_whatsapp=whats_cli,
                        servico=serv,
                        barbeiro=barb,
                        data=dia,
                        hora_inicio=h_ini,
                        hora_fim=h_fim,
                        valor_cobrado=serv.preco,
                        status="concluido",
                    )

            ag_hoje_exemplo = [
                (clientes_demo[0], "Corte com o Reis", "Reis", time(9, 30), "concluido"),
                (clientes_demo[1], "Corte + Barba com Eduardo", "Eduardo", time(10, 30), "confirmado"),
                (clientes_demo[2], "Corte com o Vitor", "Vitor", time(14, 0), "pendente"),
                (clientes_demo[3], "Corte + Barba com Luiz", "Luiz", time(15, 30), "pendente"),
                (clientes_demo[4], "Barba Premium", "Reis", time(17, 0), "confirmado"),
            ]
            for (nome_cli, whats_cli), srv_nome, barb_nome, h_ini, st in ag_hoje_exemplo:
                serv = servicos_criados[srv_nome]
                barb = barbeiros_map[barb_nome]
                h_fim = (datetime.combine(hoje, h_ini) + timedelta(minutes=serv.duracao_minutos)).time()
                Agendamento.objects.create(
                    cliente_nome=nome_cli,
                    cliente_whatsapp=whats_cli,
                    servico=serv,
                    barbeiro=barb,
                    data=hoje,
                    hora_inicio=h_ini,
                    hora_fim=h_fim,
                    valor_cobrado=serv.preco,
                    status=st,
                )

            amanha = hoje + timedelta(days=1)
            BloqueioHorario.objects.create(
                barbeiro=barbeiros_map["Reis"],
                data=amanha,
                dia_inteiro=False,
                hora_inicio=time(12, 0),
                hora_fim=time(13, 0),
                motivo="Horário de almoço (exemplo)",
            )
            self.stdout.write(self.style.SUCCESS("Agenda demonstrativa populada com os 4 barbeiros e serviços reais!"))

        self.stdout.write(self.style.SUCCESS("28 serviços reais e 4 barbeiros da Barbearia do Reis cadastrados!"))
