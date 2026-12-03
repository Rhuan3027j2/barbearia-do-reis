from datetime import time, timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone

from .models import Agendamento, Barbeiro, BloqueioHorario, HorarioFuncionamento, Servico
from .services import obter_horarios_disponiveis


class DisponibilidadeTests(TestCase):
    def setUp(self):
        self.amanha = timezone.localdate() + timedelta(days=1)
        HorarioFuncionamento.objects.create(
            dia_semana=self.amanha.weekday(),
            aberto=True,
            hora_abertura=time(9, 0),
            hora_fechamento=time(12, 0),
        )
        self.barbeiro_reis = Barbeiro.objects.create(nome="Reis", especialidade="Visagismo")
        self.barbeiro_edu = Barbeiro.objects.create(nome="Eduardo", especialidade="Corte")
        self.servico_reis = Servico.objects.create(
            nome="Corte com o Reis",
            categoria="cabelo",
            duracao_minutos=30,
            preco=Decimal("100.00"),
            barbeiro_exclusivo=self.barbeiro_reis,
        )

    def test_servico_exclusivo_respeita_barbeiro(self):
        Agendamento.objects.create(
            cliente_nome="Cliente Teste",
            cliente_whatsapp="(19) 99999-0000",
            servico=self.servico_reis,
            barbeiro=self.barbeiro_reis,
            data=self.amanha,
            hora_inicio=time(10, 0),
            hora_fim=time(10, 30),
            valor_cobrado=self.servico_reis.preco,
            status="confirmado",
        )
        # Mesmo sem passar barbeiro, o serviço exclusivo só verifica a agenda do Reis
        res = obter_horarios_disponiveis(self.amanha, self.servico_reis, None)
        horas = [s["hora"] for s in res["slots"]]
        self.assertNotIn("10:00", horas)
        self.assertIn("09:00", horas)

    def test_oculta_horario_bloqueado(self):
        BloqueioHorario.objects.create(
            barbeiro=self.barbeiro_reis,
            data=self.amanha,
            dia_inteiro=False,
            hora_inicio=time(9, 0),
            hora_fim=time(10, 0),
            motivo="Reunião",
        )
        res = obter_horarios_disponiveis(self.amanha, self.servico_reis, self.barbeiro_reis)
        horas = [s["hora"] for s in res["slots"]]
        self.assertNotIn("09:00", horas)
        self.assertNotIn("09:30", horas)
        self.assertIn("10:00", horas)
