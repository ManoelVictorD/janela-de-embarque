/* janela-de-embarque — demo 100% no navegador.
   Espelha o motor da API (src/janela_embarque/core/janela.py) sobre os
   mesmos dados versionados (demo-data.json). Saída só com textContent. */
"use strict";

var BASE = {
  "domestico/hub": 105, "domestico/grande": 90, "domestico/medio": 75,
  "internacional/hub": 180, "internacional/grande": 165, "internacional/medio": 150
};
var MINIMO = { domestico: 60, internacional: 120 };
var TETO = 300;
var AVISO = "Estimativa declarada a partir de dados embarcados versionados e " +
  "editáveis — não é recomendação oficial do aeroporto nem da companhia aérea. " +
  "Confirme sempre o horário limite de check-in e de embarque no seu bilhete.";

var dados = null;
var calculos = 0;

function el(id) { return document.getElementById(id); }

function fatorPicoDoDia(data) {
  var mes = data.getMonth() + 1;
  var d = data.getDate();
  var semana = data.getDay(); // 0 domingo ... 5 sexta, 6 sábado
  if (mes === 12 && d === 22) { return [1.9, "pico máximo registrado (22/12)"]; }
  if (mes === 12 && d >= 19 && d <= 23) { return [1.75, "pico de Natal"]; }
  if (mes === 12 && d >= 26 && d <= 30) { return [1.6, "pico de Ano Novo"]; }
  if (mes === 12 && (d === 18 || d === 24 || d === 25 || d === 31)) {
    return [1.4, "véspera/feriado de festas"];
  }
  if (mes === 12 && d >= 12) { return [1.3, "dezembro movimentado"]; }
  if (mes === 1 && d >= 2 && d <= 5) { return [1.5, "retorno de Ano Novo"]; }
  if (mes === 1 && d === 1) { return [1.2, "feriado de Ano Novo"]; }
  if (mes === 1 || mes === 7) { return [1.2, "férias escolares"]; }
  if (semana === 5 || semana === 0) { return [1.15, "sexta/domingo movimentado"]; }
  if (semana === 6) { return [1.05, "sábado"]; }
  return [1.0, "dia normal"];
}

function nivelDoFator(fator) {
  if (fator >= 1.7) { return "pico_critico"; }
  if (fator >= 1.4) { return "pico"; }
  if (fator >= 1.15) { return "movimentado"; }
  return "normal";
}

function extraHorario(horaDecimal) {
  if (horaDecimal >= 5.5 && horaDecimal < 9.5) {
    return [15, "voo no pico da manhã (05:30–09:30)"];
  }
  if (horaDecimal >= 16.5 && horaDecimal < 20.5) {
    return [15, "voo no pico do fim de tarde (16:30–20:30)"];
  }
  if ((horaDecimal >= 9.5 && horaDecimal < 11.5) ||
      (horaDecimal >= 13.5 && horaDecimal < 16.5)) {
    return [5, "voo em horário intermediário movimentado"];
  }
  return [0, "voo fora dos horários de pico"];
}

function fatorChuva(mm) {
  if (mm <= 0) { return [1.0, "sem chuva prevista no trajeto"]; }
  if (mm < 2.5) { return [1.15, "chuva fraca no trajeto"]; }
  if (mm < 10) { return [1.3, "chuva moderada no trajeto"]; }
  if (mm < 25) { return [1.5, "chuva forte no trajeto"]; }
  return [1.75, "chuva muito forte no trajeto"];
}

function dois(n) { return (n < 10 ? "0" : "") + n; }
function horaDe(data) { return dois(data.getHours()) + ":" + dois(data.getMinutes()); }

function calcular(pedido) {
  var aero = null;
  dados.aeroportos.forEach(function (item) {
    if (item.iata === pedido.aeroporto) { aero = item; }
  });
  if (!aero) { throw new Error("Aeroporto fora da base embarcada."); }
  var partesData = pedido.data.split("-");
  var partesHora = pedido.hora_voo.split(":");
  var voo = new Date(Number(partesData[0]), Number(partesData[1]) - 1,
    Number(partesData[2]), Number(partesHora[0]), Number(partesHora[1]));
  if (isNaN(voo.getTime())) { throw new Error("Data ou hora do voo inválida."); }
  if (!(pedido.chuva_mm >= 0 && pedido.chuva_mm <= 300)) {
    throw new Error("Chuva deve estar entre 0 e 300 mm.");
  }
  if (!(pedido.trajeto_min >= 5 && pedido.trajeto_min <= 600)) {
    throw new Error("Trajeto deve estar entre 5 e 600 minutos.");
  }
  var pico = fatorPicoDoDia(voo);
  var base = BASE[pedido.tipo + "/" + aero.porte];
  var extraPico = Math.min(75, Math.round((pico[0] - 1) * 60 * aero.fator_pico));
  var extraHora = extraHorario(voo.getHours() + voo.getMinutes() / 60);
  var extraBagagem = pedido.bagagem_despachada ? 20 : 0;
  var extraCheckin = pedido.checkin_online ? 0 : 15;
  var extraMobilidade = pedido.mobilidade_reduzida ? 30 : 0;
  var antecedencia = base + extraPico + extraHora[0] + extraBagagem +
    extraCheckin + extraMobilidade;
  antecedencia = Math.max(MINIMO[pedido.tipo], Math.min(TETO, antecedencia));
  var chuva = fatorChuva(pedido.chuva_mm);
  var trajetoAjustado = Math.ceil(pedido.trajeto_min * chuva[0]);
  var margem = pedido.chuva_mm >= 10 ? 20 : 10;
  var chegada = new Date(voo.getTime() - antecedencia * 60000);
  var sair = new Date(chegada.getTime() - (trajetoAjustado + margem) * 60000);
  return {
    aeroporto: { iata: aero.iata, nome: aero.nome, cidade: aero.cidade, uf: aero.uf, porte: aero.porte },
    voo: { data: pedido.data, hora: pedido.hora_voo, tipo: pedido.tipo },
    pico_do_dia: { fator: pico[0], rotulo: pico[1], nivel: nivelDoFator(pico[0]) },
    antecedencia_recomendada_min: antecedencia,
    chegar_ao_aeroporto_ate: horaDe(chegada),
    trajeto: {
      minutos_base: pedido.trajeto_min, chuva_mm: pedido.chuva_mm,
      rotulo_chuva: chuva[1], fator_chuva: chuva[0],
      minutos_ajustados: trajetoAjustado, margem_imprevisto_min: margem
    },
    sair_de_casa_ate: horaDe(sair),
    decomposicao_antecedencia: [
      { item: "base " + pedido.tipo + " em aeroporto " + aero.porte, minutos: base },
      { item: "pico do dia — " + pico[1] + " (fator " + pico[0].toFixed(2) + ")", minutos: extraPico },
      { item: extraHora[1], minutos: extraHora[0] },
      { item: "bagagem despachada", minutos: extraBagagem },
      { item: "check-in no balcão (sem check-in on-line)", minutos: extraCheckin },
      { item: "assistência de mobilidade reduzida", minutos: extraMobilidade }
    ],
    comparacao_dia_normal: {
      recomendacao_generica_min: base,
      diferenca_min: antecedencia - base
    },
    natureza: dados.natureza,
    versao_dados: dados.versao_dados,
    aviso: AVISO
  };
}

function mostrar(resultado) {
  el("resultado").hidden = false;
  el("res-sair").textContent = resultado.sair_de_casa_ate;
  el("res-chegar").textContent = resultado.chegar_ao_aeroporto_ate;
  el("res-voo").textContent = resultado.voo.hora;
  el("res-resumo").textContent =
    resultado.aeroporto.iata + " · " + resultado.aeroporto.cidade + "/" +
    resultado.aeroporto.uf + " — " + resultado.pico_do_dia.rotulo +
    " (nível " + resultado.pico_do_dia.nivel.replace("_", " ") + "). " +
    "Antecedência recomendada: " + resultado.antecedencia_recomendada_min +
    " min. Trajeto ajustado pela chuva: " + resultado.trajeto.minutos_ajustados +
    " min + " + resultado.trajeto.margem_imprevisto_min + " de margem.";
  var barras = el("res-barras");
  barras.textContent = "";
  var maior = 0;
  resultado.decomposicao_antecedencia.forEach(function (item) {
    if (item.minutos > maior) { maior = item.minutos; }
  });
  resultado.decomposicao_antecedencia.forEach(function (item) {
    if (!item.minutos) { return; }
    var linha = document.createElement("div");
    linha.className = "barra-linha";
    var rotulo = document.createElement("span");
    rotulo.textContent = item.item;
    var trilho = document.createElement("div");
    trilho.className = "barra-trilho";
    var preenchimento = document.createElement("div");
    preenchimento.className = "barra-preenchimento";
    preenchimento.style.width = Math.round((item.minutos / maior) * 100) + "%";
    trilho.appendChild(preenchimento);
    var valor = document.createElement("strong");
    valor.textContent = "+" + item.minutos + " min";
    linha.appendChild(rotulo);
    linha.appendChild(trilho);
    linha.appendChild(valor);
    barras.appendChild(linha);
  });
  var dif = resultado.comparacao_dia_normal.diferenca_min;
  el("res-comparacao").textContent = dif > 0
    ? "São " + dif + " min a mais que a recomendação genérica (" +
      resultado.comparacao_dia_normal.recomendacao_generica_min +
      " min) — é o preço do dia de pico, do horário e das suas condições."
    : "Igual à recomendação genérica: dia e horário sem pico.";
  el("json").textContent = JSON.stringify(resultado, null, 2);
}


function isoDeBr(texto) {
  // Data pt-BR dd/mm/aaaa: <input type="date"> renderiza mm/dd/yyyy e
  // <input type="time"> renderiza AM/PM conforme o locale do navegador
  // (inglês em produto pt-BR — auditoria de design 16/12/2026).
  var m = String(texto).trim().match(/^(\d{2})\/(\d{2})\/(\d{4})$/);
  if (!m) { throw new Error("Data do voo inválida: use dd/mm/aaaa (ex.: 22/12/2026)."); }
  var d = new Date(Date.UTC(Number(m[3]), Number(m[2]) - 1, Number(m[1])));
  if (d.getUTCFullYear() !== Number(m[3]) || d.getUTCMonth() !== Number(m[2]) - 1 ||
      d.getUTCDate() !== Number(m[1])) {
    throw new Error("Data do voo inválida: use dd/mm/aaaa (ex.: 22/12/2026).");
  }
  return m[3] + "-" + m[2] + "-" + m[1];
}
function brDeIso(iso) {
  var p = iso.split("-");
  return p[2] + "/" + p[1] + "/" + p[0];
}
function horaValida(texto) {
  var m = String(texto).trim().match(/^([01]\d|2[0-3]):([0-5]\d)$/);
  if (!m) { throw new Error("Hora do voo inválida: use hh:mm em 24h (ex.: 10:30)."); }
  return m[1] + ":" + m[2];
}
function mascara(evento, separador, tamanhos) {
  var digitos = evento.target.value.replace(/\D/g, "");
  var partes = [], pos = 0;
  tamanhos.forEach(function (t) { partes.push(digitos.slice(pos, pos + t)); pos += t; });
  evento.target.value = partes.filter(Boolean).join(separador);
}

function pedidoDaTela() {
  return {
    aeroporto: el("aeroporto").value,
    data: isoDeBr(el("data-voo").value),
    hora_voo: horaValida(el("hora-voo").value),
    tipo: el("tipo").value,
    chuva_mm: Number(el("chuva").value || 0),
    trajeto_min: Number(el("trajeto").value || 45),
    bagagem_despachada: el("bagagem").checked,
    checkin_online: el("checkin").checked,
    mobilidade_reduzida: el("mobilidade").checked
  };
}

function rodar() {
  if (!dados) { return; }
  try {
    var resultado = calcular(pedidoDaTela());
    el("mensagem").textContent = "";
    mostrar(resultado);
    calculos += 1;
    el("contador-calculos").textContent = String(calculos);
  } catch (erro) {
    el("mensagem").setAttribute("role", "alert");
    el("mensagem").textContent = "Erro: " + erro.message + " Ajuste os campos e tente de novo.";
  }
}

var CENARIOS = [
  { aeroporto: "BSB", data: "2026-12-22", hora: "10:30", tipo: "domestico", chuva: 0, trajeto: 50, bagagem: true, checkin: true },
  { aeroporto: "BSB", data: "2026-11-10", hora: "10:30", tipo: "domestico", chuva: 0, trajeto: 50, bagagem: false, checkin: true },
  { aeroporto: "GRU", data: "2026-12-20", hora: "21:40", tipo: "internacional", chuva: 18, trajeto: 70, bagagem: true, checkin: false },
  { aeroporto: "CGH", data: "2026-12-18", hora: "07:15", tipo: "domestico", chuva: 4, trajeto: 40, bagagem: false, checkin: true }
];

function aplicarCenario(indice) {
  var c = CENARIOS[indice];
  el("aeroporto").value = c.aeroporto;
  el("data-voo").value = brDeIso(c.data);
  el("hora-voo").value = c.hora;
  el("tipo").value = c.tipo;
  el("chuva").value = String(c.chuva);
  el("trajeto").value = String(c.trajeto);
  el("bagagem").checked = c.bagagem;
  el("checkin").checked = c.checkin;
  el("mobilidade").checked = false;
  rodar();
}

fetch("demo-data.json")
  .then(function (resposta) { return resposta.json(); })
  .then(function (json) {
    dados = json;
    var seletor = el("aeroporto");
    dados.aeroportos.forEach(function (item) {
      var opcao = document.createElement("option");
      opcao.value = item.iata;
      opcao.textContent = item.iata + " — " + item.cidade + "/" + item.uf;
      seletor.appendChild(opcao);
    });
    seletor.value = "BSB";
    el("contador-aeroportos").textContent = String(dados.aeroportos.length);
    el("versao-dados").textContent = dados.versao_dados;
    rodar();
  })
  .catch(function () {
    el("mensagem").setAttribute("role", "alert");
    el("mensagem").textContent = "Erro: não foi possível carregar os dados da demonstração. Recarregue a página para tentar de novo.";
  });

el("data-voo").addEventListener("input", function (e) { mascara(e, "/", [2, 2, 4]); });
el("hora-voo").addEventListener("input", function (e) { mascara(e, ":", [2, 2]); });
el("botao-calcular").addEventListener("click", rodar);
document.querySelectorAll(".atalhos button").forEach(function (botao) {
  botao.addEventListener("click", function () {
    aplicarCenario(Number(botao.getAttribute("data-cenario")));
  });
});
