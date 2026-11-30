// usado pelas páginas de login e de cadastro
const form = document.querySelector("form");
const mensagemAuth = document.getElementById("mensagem-auth");

// quem já está logado não precisa ver esta tela
api("/api/sessao").then(({ ok }) => {
  if (ok) window.location.href = "/";
});

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const botao = form.querySelector("button[type=submit]");
  botao.disabled = true;

  // pega todos os campos do formulário pelo atributo "name"
  const corpo = Object.fromEntries(new FormData(form));
  const { ok, dados } = await api(form.dataset.url, "POST", corpo);

  if (ok) {
    window.location.href = "/";
    return;
  }
  mensagemAuth.textContent = erroDe(dados);
  mensagemAuth.className = "erro";
  botao.disabled = false;
});
