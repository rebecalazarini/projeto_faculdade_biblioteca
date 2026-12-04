/* Front-end do Sistema de Biblioteca (HTML + JavaScript puro).
   Toda a comunicação com o servidor é feita pela API REST em /api. */

// A API roda no Flask (porta 5000). Se a página for aberta por outro servidor
// (ex.: Live Server do VS Code, porta 5500) ou como arquivo, usamos o endereço completo.
const API = location.port === "5000" ? "/api" : "http://localhost:5000/api";

const $ = (sel) => document.querySelector(sel);

/* ---------- utilidades ---------- */
function esc(texto) {               // evita injeção de HTML (XSS)
  return String(texto).replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function formatarData(texto) {
  const d = new Date(texto.replace(" ", "T"));
  return isNaN(d) ? texto : d.toLocaleString("pt-BR");
}

let temporizadorAviso;
function avisar(mensagem, tipo = "sucesso") {
  const el = $("#aviso");
  el.textContent = mensagem;
  el.className = tipo;
  el.hidden = false;
  clearTimeout(temporizadorAviso);
  temporizadorAviso = setTimeout(() => (el.hidden = true), 4000);
}

async function requisicao(caminho, opcoes = {}) {
  const resposta = await fetch(API + caminho, {
    headers: { "Content-Type": "application/json" },
    ...opcoes,
  });
  const dados = await resposta.json().catch(() => ({}));
  if (!resposta.ok) throw new Error(dados.erro || "Erro inesperado no servidor.");
  return dados;
}

const enviar = (caminho, corpo) =>
  requisicao(caminho, { method: "POST", body: JSON.stringify(corpo) });

// Executa uma ação e mostra o erro (se houver) em um aviso vermelho
async function tentar(acao) {
  try { await acao(); } catch (e) { avisar(e.message, "erro"); }
}

function tabela(colunas, linhas, vazio = "Nenhum registro encontrado.") {
  if (!linhas.length) return `<p class="vazio">${vazio}</p>`;
  const cab = colunas.map((c) => `<th>${c.titulo}</th>`).join("");
  const corpo = linhas.map((l) =>
    `<tr>${colunas.map((c) => `<td>${c.valor(l)}</td>`).join("")}</tr>`).join("");
  return `<div class="tabela-rolagem"><table><thead><tr>${cab}</tr></thead><tbody>${corpo}</tbody></table></div>`;
}

/* ---------- definição das colunas ---------- */
const colunasLivros = [
  { titulo: "Cód.", valor: (l) => l.id },
  { titulo: "Título", valor: (l) => esc(l.titulo) },
  { titulo: "Autor", valor: (l) => esc(l.autor) },
  { titulo: "Ano", valor: (l) => l.ano },
  { titulo: "Disponíveis", valor: (l) => `${l.copias_disponiveis}/${l.copias_total}` },
  { titulo: "Situação", valor: (l) => l.copias_disponiveis > 0
      ? '<span class="etiqueta ok">Disponível</span>'
      : '<span class="etiqueta esgotado">Esgotado</span>' },
];
const colunasUsuarios = [
  { titulo: "Identificação", valor: (u) => esc(u.identificacao) },
  { titulo: "Nome", valor: (u) => esc(u.nome) },
  { titulo: "Contato", valor: (u) => esc(u.contato) },
];
const colunasEmprestimos = [
  { titulo: "Livro", valor: (e) => esc(e.titulo) },
  { titulo: "Usuário", valor: (e) => esc(e.nome) },
  { titulo: "Identificação", valor: (e) => esc(e.identificacao) },
  { titulo: "Emprestado em", valor: (e) => formatarData(e.data_emprestimo) },
];

/* ---------- abas ---------- */
document.querySelectorAll("#abas button").forEach((botao) => {
  botao.addEventListener("click", () => {
    document.querySelectorAll("#abas button").forEach((b) => b.classList.toggle("ativa", b === botao));
    document.querySelectorAll(".aba").forEach((s) => (s.hidden = s.id !== botao.dataset.aba));
    atualizarAba(botao.dataset.aba);
  });
});

function atualizarAba(nome) {
  tentar(() => ({
    livros: carregarLivros, usuarios: carregarUsuarios,
    emprestimos: carregarEmprestimos, relatorios: carregarRelatorio,
  }[nome]()));
}

/* ---------- livros ---------- */
async function carregarLivros() {
  const parametros = new URLSearchParams();
  new FormData($("#form-busca")).forEach((v, k) => v.trim() && parametros.append(k, v.trim()));
  const livros = await requisicao("/livros?" + parametros);
  $("#tabela-livros").innerHTML = tabela(colunasLivros, livros, "Nenhum livro encontrado.");
}

$("#form-busca").addEventListener("submit", (e) => { e.preventDefault(); tentar(carregarLivros); });
$("#limpar-busca").addEventListener("click", () => { $("#form-busca").reset(); tentar(carregarLivros); });

$("#form-livro").addEventListener("submit", (e) => {
  e.preventDefault();
  tentar(async () => {
    const f = Object.fromEntries(new FormData(e.target));
    const livro = await enviar("/livros", f);
    avisar(`Livro cadastrado! Código: ${livro.id}`);
    e.target.reset();
    await carregarLivros();
  });
});

/* ---------- usuários ---------- */
async function carregarUsuarios() {
  $("#tabela-usuarios").innerHTML = tabela(colunasUsuarios, await requisicao("/usuarios"),
    "Nenhum usuário cadastrado.");
}

$("#form-usuario").addEventListener("submit", (e) => {
  e.preventDefault();
  tentar(async () => {
    await enviar("/usuarios", Object.fromEntries(new FormData(e.target)));
    avisar("Usuário cadastrado com sucesso!");
    e.target.reset();
    await carregarUsuarios();
  });
});

/* ---------- empréstimos e devoluções ---------- */
function preencherSelect(select, itens, rotulo, valor, textoVazio) {
  select.innerHTML = itens.length
    ? itens.map((i) => `<option value="${esc(valor(i))}">${esc(rotulo(i))}</option>`).join("")
    : `<option value="">${textoVazio}</option>`;
}

async function carregarEmprestimos() {
  const [disponiveis, usuarios, ativos] = await Promise.all([
    requisicao("/livros/disponiveis"), requisicao("/usuarios"), requisicao("/emprestimos"),
  ]);
  preencherSelect($("#sel-livro"), disponiveis,
    (l) => `${l.titulo} (${l.copias_disponiveis} disp.)`, (l) => l.id, "Nenhum livro disponível");
  preencherSelect($("#sel-usuario"), usuarios,
    (u) => `${u.nome} (${u.identificacao})`, (u) => u.identificacao, "Nenhum usuário cadastrado");
  preencherSelect($("#sel-devolucao"), ativos,
    (e) => `${e.titulo} — ${e.nome}`, (e) => `${e.livro_id}|${e.identificacao}`, "Nenhum empréstimo ativo");
  $("#tabela-emprestimos").innerHTML = tabela(colunasEmprestimos, ativos, "Nenhum empréstimo em andamento.");
}

$("#form-emprestar").addEventListener("submit", (e) => {
  e.preventDefault();
  tentar(async () => {
    const f = Object.fromEntries(new FormData(e.target));
    const r = await enviar("/emprestimos", f);
    avisar(r.mensagem);
    await carregarEmprestimos();
  });
});

$("#form-devolver").addEventListener("submit", (e) => {
  e.preventDefault();
  tentar(async () => {
    const [livro_id, identificacao] = $("#sel-devolucao").value.split("|");
    const r = await enviar("/devolucoes", { livro_id, identificacao });
    avisar(r.mensagem);
    await carregarEmprestimos();
  });
});

/* ---------- relatórios ---------- */
async function carregarRelatorio() {
  const tipo = $("#sel-relatorio").value;
  let colunas, dados;
  if (tipo === "disponiveis") { colunas = colunasLivros; dados = await requisicao("/livros/disponiveis"); }
  else if (tipo === "emprestados") { colunas = colunasEmprestimos; dados = await requisicao("/emprestimos"); }
  else if (tipo === "usuarios") { colunas = colunasUsuarios; dados = await requisicao("/usuarios"); }
  else { colunas = colunasLivros; dados = await requisicao("/livros"); }
  $("#resumo").textContent = `Total de registros: ${dados.length}`;
  $("#tabela-relatorio").innerHTML = tabela(colunas, dados);
}
$("#sel-relatorio").addEventListener("change", () => tentar(carregarRelatorio));

/* ---------- inicialização ---------- */
atualizarAba("livros");
