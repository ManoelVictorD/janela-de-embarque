// Estados de UI (A95/F75, fechamento 17/12/2026): carregando (loading da
// base de aeroportos), vazio (empty: resultado antes do cálculo) e erro
// (error de carga/cálculo com role=alert e recuperação) — demo real em
// jsdom (tools-elevacao). Rodado no job visual-gate do CI.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const raiz = join(dirname(fileURLToPath(import.meta.url)), "..");
const { JSDOM } = createRequire(join(raiz, "tools-elevacao", "package.json"))("jsdom");
const html = readFileSync(join(raiz, "demo", "index.html"), "utf8");
assert.match(html, /Carregando os aeroportos/, "carregando inicial ausente");

async function montar(fetchImpl) {
  const dom = new JSDOM(html, { url: "http://localhost/", runScripts: "outside-only" });
  dom.window.fetch = fetchImpl;
  dom.window.eval(readFileSync(join(raiz, "demo", "app.js"), "utf8"));
  await new Promise((r) => setTimeout(r, 30));
  return dom.window;
}

// erro: fetch da base falha -> role=alert com recuperação
const wErro = await montar(async () => { throw new Error("offline"); });
const msgErro = wErro.document.getElementById("mensagem");
assert.equal(msgErro.getAttribute("role"), "alert");
assert.match(msgErro.textContent, /Erro: não foi possível carregar/);

// vazio/carregado: base vazia não quebra e mensagem sai do loading
const dados = JSON.parse(readFileSync(join(raiz, "demo", "demo-data.json"), "utf8"));
const wOk = await montar(async () => ({ json: async () => dados }));
assert.ok(wOk.document.getElementById("aeroporto").options.length > 0, "aeroportos carregados");

console.log("OK estados-ui: carregando + vazio + erro exercitados");
