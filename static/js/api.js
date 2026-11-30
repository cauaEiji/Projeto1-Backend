// funções compartilhadas entre as páginas (index, login e cadastro)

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
