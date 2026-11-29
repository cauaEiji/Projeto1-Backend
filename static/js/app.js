const ITENS_POR_PAGINA = 5;

let usuarioAtual = null;
let perfilAbertoId = null;

const areaLogin = document.getElementById("area-login");
const areaUsuario = document.getElementById("area-usuario");
const mensagemUsuario = document.getElementById("mensagem-usuario");
const secaoEvento = document.getElementById("secao-evento");
const mensagem = document.getElementById("mensagem");
const campoBusca = document.getElementById("busca");
const perfil = document.getElementById("perfil");

// faz a requisição e devolve { ok, status, dados }
async function api(url, metodo = "GET", corpo = null) {
  const opcoes = { method: metodo, headers: {} };
  if (corpo) {
    opcoes.headers["Content-Type"] = "application/json";
    opcoes.body = JSON.stringify(corpo);
  }
  const resp = await fetch(url, opcoes);
  const dados = await resp.json();
  return { ok: resp.ok, status: resp.status, dados };
}

function erroDe(dados) {
  return dados.erro || dados.detail || "Erro inesperado";
}

function mostrarMensagem(texto, tipo, elemento = mensagem) {
  elemento.textContent = texto;
  elemento.className = tipo;
}

function formatarData(iso) {
  const [ano, mes, dia] = iso.split("-");
  return `${dia}/${mes}/${ano}`;
}

function renderPaginacao(container, pagina, onMudarPagina) {
  container.innerHTML = "";
  if (pagina.total_pages <= 1) return;

  const anterior = document.createElement("button");
  anterior.type = "button";
  anterior.textContent = "Anterior";
  anterior.className = "secundario";
  anterior.disabled = pagina.page <= 1;
  anterior.addEventListener("click", () => onMudarPagina(pagina.page - 1));

  const texto = document.createElement("span");
  texto.textContent = `Página ${pagina.page} de ${pagina.total_pages} (${pagina.total} itens)`;

  const proxima = document.createElement("button");
  proxima.type = "button";
  proxima.textContent = "Próxima";
  proxima.className = "secundario";
  proxima.disabled = pagina.page >= pagina.total_pages;
  proxima.addEventListener("click", () => onMudarPagina(pagina.page + 1));

  container.append(anterior, texto, proxima);
}

// textContent é usado em todo lugar: o navegador nunca interpreta o texto como HTML (XSS)
function criarItemEvento(ev) {
  const li = document.createElement("li");

  const info = document.createElement("div");
  info.className = "info";

  const titulo = document.createElement("strong");
  titulo.textContent = ev.titulo;

  const quando = document.createElement("p");
  quando.textContent = `Dia: ${formatarData(ev.data)}${ev.hora ? " às " + ev.hora : ""}`;

  const local = document.createElement("p");
  local.textContent = `Local: ${ev.local}`;

  const autor = document.createElement("p");
  const linkAutor = document.createElement("a");
  linkAutor.href = "#perfil";
  linkAutor.className = "autor";
  linkAutor.textContent = ev.autor;
  linkAutor.addEventListener("click", (e) => {
    e.preventDefault();
    abrirPerfil(ev.usuario_id);
  });
  autor.append("Autor: ", linkAutor);

  info.append(titulo, quando, local, autor);

  if (ev.descricao) {
    const desc = document.createElement("p");
    desc.textContent = ev.descricao;
    info.append(desc);
  }

  li.append(info);

  // só o autor vê o botão de excluir (o servidor também confere)
  if (usuarioAtual && usuarioAtual.id === ev.usuario_id) {
    const btn = document.createElement("button");
    btn.className = "excluir";
    btn.textContent = "Excluir";
    btn.addEventListener("click", () => excluirEvento(ev.id));
    li.append(btn);
  }
  return li;
}

function renderEventos(ul, eventos) {
  ul.innerHTML = "";
  if (eventos.length === 0) {
    const li = document.createElement("li");
    li.className = "vazio";
    li.textContent = "Nenhum evento encontrado.";
    ul.append(li);
  } else {
    eventos.forEach((ev) => ul.append(criarItemEvento(ev)));
  }
}

// carrega uma página de eventos (filtros: nome, usuario_id) numa lista
async function carregarLista(ul, paginacao, filtros, pagina) {
  const params = new URLSearchParams({ page: pagina, per_page: ITENS_POR_PAGINA, ...filtros });
  const { ok, dados } = await api(`/api/eventos?${params}`);
  if (!ok) {
    mostrarMensagem(erroDe(dados), "erro");
    return;
  }
  renderEventos(ul, dados.items);
  renderPaginacao(paginacao, dados, (p) => carregarLista(ul, paginacao, filtros, p));
}

function carregarEventos(pagina = 1) {
  const nome = campoBusca.value.trim();
  carregarLista(
    document.getElementById("lista"),
    document.getElementById("paginacao-eventos"),
    nome ? { nome } : {},
    pagina
  );
}

function carregarMeusEventos() {
  if (!usuarioAtual) return;
  carregarLista(
    document.getElementById("meus-eventos"),
    document.getElementById("paginacao-meus"),
    { usuario_id: usuarioAtual.id },
    1
  );
}

async function buscarUsuarios(nome) {
  const { dados: usuarios } = await api(`/api/usuarios?${new URLSearchParams({ nome })}`);
  const listaUsuarios = document.getElementById("lista-usuarios");

  listaUsuarios.innerHTML = "";
  if (usuarios.length === 0) {
    const li = document.createElement("li");
    li.className = "vazio";
    li.textContent = "Nenhum usuário encontrado.";
    listaUsuarios.append(li);
    return;
  }

  usuarios.forEach((u) => {
    const li = document.createElement("li");

    const info = document.createElement("div");
    info.className = "info";
    const nomeUsuario = document.createElement("strong");
    nomeUsuario.textContent = u.nome;
    const email = document.createElement("p");
    email.textContent = u.email;
    info.append(nomeUsuario, email);

    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = "Ver perfil";
    btn.addEventListener("click", () => abrirPerfil(u.id));

    li.append(info, btn);
    listaUsuarios.append(li);
  });
}

async function abrirPerfil(id) {
  const { ok, dados } = await api(`/api/usuarios/${id}`);
  if (!ok) return;

  perfilAbertoId = id;
  document.getElementById("perfil-nome").textContent = dados.nome;
  document.getElementById("perfil-email").textContent = dados.email;
  document.getElementById("perfil-total").textContent = `Eventos publicados: ${dados.total_eventos}`;
  carregarLista(
    document.getElementById("perfil-eventos"),
    document.getElementById("paginacao-perfil"),
    { usuario_id: id },
    1
  );

  perfil.hidden = false;
  document.getElementById("secao-usuarios").scrollIntoView({ behavior: "smooth" });
}

function atualizarListas() {
  carregarMeusEventos();
  carregarEventos();
  if (!perfil.hidden) abrirPerfil(perfilAbertoId);
}

function entrar(usuario) {
  usuarioAtual = usuario;
  document.getElementById("usuario-atual").textContent = `Olá, ${usuario.nome} (${usuario.email}). Seus eventos:`;
  areaLogin.hidden = true;
  areaUsuario.hidden = false;
  secaoEvento.hidden = false;
  atualizarListas();
}

function sair() {
  usuarioAtual = null;
  areaLogin.hidden = false;
  areaUsuario.hidden = true;
  secaoEvento.hidden = true;
  atualizarListas();
}

async function excluirEvento(id) {
  const { ok, dados } = await api(`/api/eventos/${id}`, "DELETE");
  mostrarMensagem(ok ? "Evento excluído." : erroDe(dados), ok ? "ok" : "erro", mensagemUsuario);
  atualizarListas();
}

document.getElementById("form-login").addEventListener("submit", async (e) => {
  e.preventDefault();
  const { ok, dados } = await api("/api/sessao", "POST", {
    email: document.getElementById("login-email").value,
    senha: document.getElementById("login-senha").value,
  });
  if (!ok) {
    mostrarMensagem(erroDe(dados), "erro", mensagemUsuario);
    return;
  }
  e.target.reset();
  mostrarMensagem("", "", mensagemUsuario);
  entrar(dados);
});

document.getElementById("form-cadastro").addEventListener("submit", async (e) => {
  e.preventDefault();
  const { ok, dados } = await api("/api/usuarios", "POST", {
    nome: document.getElementById("cadastro-nome").value,
    email: document.getElementById("cadastro-email").value,
    senha: document.getElementById("cadastro-senha").value,
  });
  if (!ok) {
    mostrarMensagem(erroDe(dados), "erro", mensagemUsuario);
    return;
  }
  e.target.reset();
  mostrarMensagem("Usuário cadastrado!", "ok", mensagemUsuario);
  entrar(dados);
});

document.getElementById("sair").addEventListener("click", async () => {
  await api("/api/sessao", "DELETE");
  mostrarMensagem("", "", mensagemUsuario);
  sair();
});

document.getElementById("form-evento").addEventListener("submit", async (e) => {
  e.preventDefault();
  const { ok, status, dados } = await api("/api/eventos", "POST", {
    titulo: document.getElementById("titulo").value,
    local: document.getElementById("local").value,
    data: document.getElementById("data").value,
    hora: document.getElementById("hora").value || null,
    descricao: document.getElementById("descricao").value,
  });

  if (ok) {
    mostrarMensagem("Evento cadastrado!", "ok");
    e.target.reset();
    atualizarListas();
  } else {
    mostrarMensagem(erroDe(dados), "erro");
    if (status === 401) sair();
  }
});

document.getElementById("form-busca").addEventListener("submit", (e) => {
  e.preventDefault();
  carregarEventos();
});

document.getElementById("limpar").addEventListener("click", () => {
  campoBusca.value = "";
  carregarEventos();
});

document.getElementById("form-usuarios").addEventListener("submit", (e) => {
  e.preventDefault();
  buscarUsuarios(document.getElementById("busca-usuario").value.trim());
});

document.getElementById("fechar-perfil").addEventListener("click", () => {
  perfil.hidden = true;
  perfilAbertoId = null;
});

// ao abrir a página, verifica se já existe uma sessão ativa
api("/api/sessao").then(({ ok, dados }) => (ok ? entrar(dados) : carregarEventos()));
