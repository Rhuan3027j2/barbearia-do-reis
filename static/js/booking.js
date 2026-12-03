/* ==========================================================================
   FLUXO INTERATIVO DE AGENDAMENTO EM TEMPO REAL (AJAX + BARBEIRO EXCLUSIVO)
   ========================================================================== */
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("bookingForm");
  if (!form) return;

  const apiUrl = form.dataset.apiUrl;
  const inputServico = document.getElementById("inputServicoId");
  const inputBarbeiro = document.getElementById("inputBarbeiroId");
  const inputData = document.getElementById("inputData");
  const inputHora = document.getElementById("inputHora");
  const slotsContainer = document.getElementById("slotsContainer");

  const resumoServico = document.getElementById("resumoServico");
  const resumoBarbeiro = document.getElementById("resumoBarbeiro");
  const resumoData = document.getElementById("resumoData");
  const resumoHora = document.getElementById("resumoHora");
  const resumoDuracao = document.getElementById("resumoDuracao");
  const resumoPreco = document.getElementById("resumoPreco");
  const btnConfirmar = document.getElementById("btnConfirmar");
  const resumoHint = document.getElementById("resumoHint");
  const whatsInput = document.getElementById("cliente_whatsapp");
  const lockHint = document.getElementById("barbeiroLockHint");
  const barbeiroBtns = document.querySelectorAll("[data-select-barbeiro]");

  // Filtro + busca dentro do Passo 1
  const bSearch = document.getElementById("bookingServiceSearch");
  const bPills = document.querySelectorAll("[data-bcat]");
  const bCols = document.querySelectorAll(".booking-service-col");
  let activeBCat = "all";

  function filterBookingServices() {
    const q = (bSearch ? bSearch.value : "").trim().toLowerCase();
    bCols.forEach((col) => {
      const catOk = activeBCat === "all" || col.dataset.bcatItem === activeBCat;
      const txtOk = !q || (col.dataset.bsearch || "").includes(q);
      col.classList.toggle("d-none", !(catOk && txtOk));
    });
  }

  bPills.forEach((p) => {
    p.addEventListener("click", () => {
      bPills.forEach((x) => x.classList.remove("active"));
      p.classList.add("active");
      activeBCat = p.dataset.bcat;
      filterBookingServices();
    });
  });
  if (bSearch) bSearch.addEventListener("input", filterBookingServices);

  function formatarDataBR(isoDate) {
    if (!isoDate || !isoDate.includes("-")) return "—";
    const [y, m, d] = isoDate.split("-");
    return `${d}/${m}/${y}`;
  }

  function atualizarPassos() {
    const step = inputHora.value ? 4 : inputServico.value ? 3 : 1;
    document.querySelectorAll("[data-step-indicator]").forEach((el) => {
      const num = parseInt(el.dataset.stepIndicator, 10);
      el.classList.toggle("active", num <= step);
    });

    const pronto = Boolean(inputServico.value && inputData.value && inputHora.value);
    btnConfirmar.disabled = !pronto;
    resumoHint.textContent = pronto
      ? "Tudo pronto! Preencha seu nome e WhatsApp e confirme."
      : "Escolha serviço e horário para liberar a confirmação.";
  }

  function aplicarRegraBarbeiroExclusivo(exclusivoId, exclusivoNome) {
    if (exclusivoId) {
      barbeiroBtns.forEach((btn) => {
        const isMatch = btn.dataset.selectBarbeiro === exclusivoId;
        btn.classList.toggle("selected", isMatch);
        btn.disabled = !isMatch;
      });
      inputBarbeiro.value = exclusivoId;
      resumoBarbeiro.textContent = exclusivoNome || "Profissional exclusivo";
      if (lockHint) lockHint.classList.remove("d-none");
    } else {
      barbeiroBtns.forEach((btn) => {
        btn.disabled = false;
      });
      if (lockHint) lockHint.classList.add("d-none");
    }
  }

  async function carregarHorarios() {
    inputHora.value = "";
    resumoHora.textContent = "Não selecionado";
    resumoData.textContent = formatarDataBR(inputData.value);
    atualizarPassos();

    if (!inputServico.value || !inputData.value) {
      slotsContainer.innerHTML = `<p class="text-muted-custom small mb-0">Selecione um serviço acima para carregar os horários livres.</p>`;
      return;
    }

    slotsContainer.innerHTML = `<div class="text-muted-custom small"><span class="spinner-border spinner-border-sm me-2"></span>Consultando agenda...</div>`;

    try {
      const params = new URLSearchParams({
        servico: inputServico.value,
        barbeiro: inputBarbeiro.value || "qualquer",
        data: inputData.value,
      });
      const resp = await fetch(`${apiUrl}?${params.toString()}`);
      const data = await resp.json();

      if (!data.slots || !data.slots.length) {
        slotsContainer.innerHTML = `<div class="text-warning small">${data.mensagem || "Nenhum horário livre nesta data."}</div>`;
        return;
      }

      slotsContainer.innerHTML = "";
      data.slots.forEach((slot) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "slot-btn";
        btn.textContent = slot.hora;
        btn.addEventListener("click", () => {
          slotsContainer.querySelectorAll(".slot-btn").forEach((b) => b.classList.remove("selected"));
          btn.classList.add("selected");
          inputHora.value = slot.hora;
          resumoHora.textContent = slot.hora;
          atualizarPassos();
        });
        slotsContainer.appendChild(btn);
      });
    } catch (err) {
      slotsContainer.innerHTML = `<div class="text-danger small">Erro ao consultar horários. Recarregue a página e tente novamente.</div>`;
    }
  }

  document.querySelectorAll("[data-select-servico]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-select-servico]").forEach((b) => b.classList.remove("selected"));
      btn.classList.add("selected");
      inputServico.value = btn.dataset.selectServico;
      resumoServico.textContent = btn.dataset.servicoNome;
      resumoDuracao.textContent = btn.dataset.servicoDuracao;
      resumoPreco.textContent = btn.dataset.servicoPreco;
      aplicarRegraBarbeiroExclusivo(btn.dataset.barbeiroExclusivo, btn.dataset.barbeiroExclusivoNome);
      carregarHorarios();
    });
  });

  barbeiroBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      if (btn.disabled) return;
      barbeiroBtns.forEach((b) => b.classList.remove("selected"));
      btn.classList.add("selected");
      inputBarbeiro.value = btn.dataset.selectBarbeiro;
      resumoBarbeiro.textContent = btn.dataset.barbeiroNome;
      carregarHorarios();
    });
  });

  inputData.addEventListener("change", carregarHorarios);

  if (whatsInput) {
    whatsInput.addEventListener("input", () => {
      let v = whatsInput.value.replace(/\D/g, "").slice(0, 11);
      if (v.length > 6) {
        v = `(${v.slice(0, 2)}) ${v.slice(2, 7)}-${v.slice(7)}`;
      } else if (v.length > 2) {
        v = `(${v.slice(0, 2)}) ${v.slice(2)}`;
      }
      whatsInput.value = v;
    });
  }

  const preBtn = document.querySelector("[data-select-servico].selected");
  resumoData.textContent = formatarDataBR(inputData.value);
  if (preBtn) {
    preBtn.click();
  }
});
