<div align="center">
  <img src="static/img/logo-reis.svg" alt="Barbearia do Reis" width="96" />
  <h1>Barbearia do Reis — Sistema de Agendamento Online</h1>
  <p>
    <strong>"Do melhor corte... ao melhor espaço. Evoluímos por você!"</strong>
  </p>
  <p>
    Plataforma web Full Stack de agendamento online e gestão operacional desenvolvida sob medida para a <strong>Barbearia do Reis</strong> (Araras/SP).
  </p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/Django-5.x-092E20?style=for-the-badge&logo=django&logoColor=white" alt="Django" />
    <img src="https://img.shields.io/badge/PostgreSQL-Neon-336791?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL" />
    <img src="https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white" alt="Bootstrap 5" />
    <img src="https://img.shields.io/badge/JavaScript-ES6+-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black" alt="JavaScript" />
  </p>
</div>

---

## Sobre o Projeto

Este projeto nasceu como uma solução completa de **presença digital e agendamento próprio**, criada para substituir plataformas terceirizadas genéricas por um sistema com a identidade visual oficial da **Barbearia do Reis** (preto, branco e vermelho), sem taxas por agendamento e com painel administrativo integrado.

> **Demonstração Online:** `[LINK-DO-RENDER-AQUI]`  
> **Painel Gerencial:** `[LINK-DO-RENDER-AQUI]/painel/` *(Usuário demo: `admin` | Senha: `reis2026`)*

---

## Prévia da Interface

<div align="center">
  <img src="static/img/hero-barber.png" alt="Prévia do sistema de agendamento da Barbearia do Reis" width="100%" />
</div>

---

## Principais Funcionalidades

### Experiência do Cliente
- **Catálogo Completo e Inteligente:** 28 serviços organizados em 7 categorias (*Cabelo*, *Barba*, *Corte + Barba*, *Estética Facial*, *Corte+Barba com Toalha Quente*, *Selagem* e *Sobrancelha*) com busca instantânea e filtro por categoria.
- **Agendamento em 4 Passos sem Conflitos:** consulta em tempo real via API REST (`/api/horarios-disponiveis/`) que calcula horários livres considerando a duração de cada serviço, expediente, bloqueios e agendamentos já existentes.
- **Vínculo Automático de Profissional:** serviços exclusivos de um barbeiro (como *Corte com o Reis*, *Corte com o Eduardo*, *Corte com o Vitor* ou *Corte com Luiz*) selecionam automaticamente o profissional correto, enquanto a opção *"Sem preferência"* equilibra a agenda da equipe.
- **Comprovante Inteligente (`REIS-XXXX`):** gera código único de reserva, link direto para envio de confirmação no WhatsApp da barbearia e botão para salvar o compromisso no **Google Agenda**.
- **Autoconsulta e Cancelamento (`/consultar/`):** o cliente localiza ou cancela seu horário informando apenas o código ou número de WhatsApp.

### Painel Gerencial (`/painel/`)
- **Indicadores e Gráficos (Chart.js):** acompanhamento de clientes do dia, pendentes de confirmação, faturamento diário/mensal, gráfico dos últimos 7 dias e ranking de serviços mais procurados.
- **Gestão da Agenda Diária:** filtros por data, profissional e status, com botões de 1 clique (*Confirmar*, *Concluir*, *Cancelar*) e disparo rápido de lembrete pelo WhatsApp.
- **Controle Total do Negócio:** cadastro e edição de preços, durações, profissionais e **bloqueio de horários, folgas ou feriados** com reflexo imediato na agenda pública.

---

## Arquitetura e Tecnologias

| Camada | Tecnologias |
| :--- | :--- |
| **Backend** | Python, Django 5, Django ORM, Atomic Transactions |
| **Banco de Dados** | SQLite (desenvolvimento local) • PostgreSQL / Neon (produção) |
| **Frontend** | HTML5 semântico, CSS3 customizado, Bootstrap 5.3, Bootstrap Icons |
| **Interatividade** | JavaScript puro (Fetch API) e Chart.js |
| **Deploy** | Gunicorn, WhiteNoise e Render |

---

## Como Executar Localmente

```bash
# 1. Clone o repositório
git clone [https://github.com/SEU-USUARIO/barbearia-do-reis.git](https://github.com/SEU-USUARIO/barbearia-do-reis.git)
cd barbearia-do-reis

# 2. Crie e ative o ambiente virtual
python -m venv venv
# Windows (PowerShell):
venv\Scripts\Activate.ps1
# Linux / macOS:
source venv/bin/activate

# 3. Instale as dependências
python -m pip install -r requirements.txt

# 4. Aplique as migrações e popule os dados iniciais
python manage.py migrate
python manage.py seed_barbearia

# 5. Inicie o servidor local
python manage.py runserver

Acesse http://127.0.0.1:8000/ no navegador.

Testes Automatizados
O sistema conta com testes unitários validando a prevenção de conflitos de horário, bloqueios manuais e vínculo exclusivo de barbeiros:

Bash
python manage.py test agendamento

Autor
Desenvolvido por Rhuan Rafael Milares Alvarinho — Desenvolvedor Web Full Stack.