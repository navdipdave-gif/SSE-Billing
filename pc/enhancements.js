/* SSE BILLING PC enhancements - safe additive layer */
(function () {
  "use strict";
  var SPECIAL_KEY = "sse_pc_special_rates_v1";
  function readSpecial() {
    try { return JSON.parse(localStorage.getItem(SPECIAL_KEY) || "{}") || {}; }
    catch (e) { return {}; }
  }
  function writeSpecial(data) { localStorage.setItem(SPECIAL_KEY, JSON.stringify(data)); }
  function dbNow() {
    try { return typeof db !== "undefined" ? db : {clients:[], rates:[], invoices:[]}; }
    catch (e) { return {clients:[], rates:[], invoices:[]}; }
  }
  function el(id) { return document.getElementById(id); }
  function safeText(value) { return String(value == null ? "" : value); }
  function localDate() {
    var d = new Date();
    return d.getFullYear() + "-" + String(d.getMonth()+1).padStart(2,"0") + "-" + String(d.getDate()).padStart(2,"0");
  }
  function customRate(clientId, serviceName) {
    var data = readSpecial(), row = data[clientId] || {};
    var key = safeText(serviceName).trim().toLowerCase();
    return Object.prototype.hasOwnProperty.call(row, key) ? Number(row[key]) : null;
  }
  function selectedClient() {
    var id = el("invClient") ? el("invClient").value : "";
    return dbNow().clients.find(function (c) { return c.id === id; }) || null;
  }
  function selectedService() {
    var select = el("invItem"), rates = dbNow().rates;
    return select && select.value !== "" ? rates[Number(select.value)] : null;
  }
  function applyInvoiceRate() {
    var client = selectedClient(), service = selectedService();
    if (!client || !service || !el("invRate")) return;
    var special = customRate(client.id, service.name);
    el("invRate").value = (special !== null && Number.isFinite(special)) ? special : (Number(service.rate) || 0);
  }
  function addSpecialRateCard() {
    var panel = el("rates");
    if (!panel || el("specialRateCard")) return;
    var card = document.createElement("div");
    card.className = "card";
    card.id = "specialRateCard";
    card.innerHTML =
      '<h3>Customer-Wise Special Rates</h3>' +
      '<p class="muted">Set a separate rate for a selected customer and service. If no special rate is saved, the standard Rate Master rate is used.</p>' +
      '<div class="grid">' +
      '<label>Customer<select id="specialCustomer"><option value="">Select customer</option></select></label>' +
      '<label>Test / Service<select id="specialService"><option value="">Select service</option></select></label>' +
      '<label>Special Rate (₹)<input id="specialValue" type="number" min="0" step="0.01" placeholder="Enter rate"></label>' +
      '</div><button type="button" class="primary" id="saveSpecialRate">Save Special Rate</button> ' +
      '<button type="button" class="secondary" id="clearSpecialRate">Use Standard Rate</button>' +
      '<div class="muted" id="specialRateMessage" aria-live="polite"></div>' +
      '<div class="tablewrap"><table><thead><tr><th>Customer</th><th>Service</th><th>Special Rate</th><th>Action</th></tr></thead><tbody id="specialRateRows"></tbody></table></div>';
    panel.appendChild(card);
    el("specialCustomer").addEventListener("change", loadSpecialValue);
    el("specialService").addEventListener("change", loadSpecialValue);
    el("saveSpecialRate").addEventListener("click", saveSpecialRate);
    el("clearSpecialRate").addEventListener("click", clearSpecialRate);
    refreshSpecialOptions();
  }
  function refreshSpecialOptions() {
    var c = el("specialCustomer"), s = el("specialService");
    if (!c || !s) return;
    var oldC = c.value, oldS = s.value, db = dbNow();
    c.innerHTML = '<option value="">Select customer</option>';
    db.clients.forEach(function (x) {
      var o = document.createElement("option"); o.value = x.id; o.textContent = x.name; c.appendChild(o);
    });
    s.innerHTML = '<option value="">Select service</option>';
    db.rates.forEach(function (x, i) {
      var o = document.createElement("option"); o.value = String(i); o.textContent = x.name; s.appendChild(o);
    });
    if (db.clients.some(function(x){return x.id===oldC;})) c.value = oldC;
    if (db.rates[Number(oldS)]) s.value = oldS;
    loadSpecialValue();
    renderSpecialRows();
  }
  function loadSpecialValue() {
    var client = el("specialCustomer") && el("specialCustomer").value;
    var serviceIndex = el("specialService") && el("specialService").value;
    var service = serviceIndex !== "" ? dbNow().rates[Number(serviceIndex)] : null;
    var value = el("specialValue");
    if (!value) return;
    var v = client && service ? customRate(client, service.name) : null;
    value.value = v === null ? "" : String(v);
  }
  function saveSpecialRate() {
    var clientId = el("specialCustomer").value, index = el("specialService").value;
    var service = index !== "" ? dbNow().rates[Number(index)] : null;
    var value = el("specialValue").value, amount = Number(value);
    if (!clientId || !service || value === "" || !Number.isFinite(amount) || amount < 0) {
      el("specialRateMessage").textContent = "Select customer and service, then enter a valid rate (zero is allowed).";
      return;
    }
    var data = readSpecial(), key = service.name.trim().toLowerCase();
    if (!data[clientId]) data[clientId] = {};
    data[clientId][key] = Math.round((amount + Number.EPSILON) * 100) / 100;
    writeSpecial(data);
    el("specialRateMessage").textContent = "Special rate saved. It will apply when this customer and service are selected in a new invoice.";
    renderSpecialRows();
    applyInvoiceRate();
  }
  function clearSpecialRate() {
    var clientId = el("specialCustomer").value, index = el("specialService").value;
    var service = index !== "" ? dbNow().rates[Number(index)] : null;
    if (!clientId || !service) { el("specialRateMessage").textContent = "Select customer and service first."; return; }
    var data = readSpecial(), key = service.name.trim().toLowerCase();
    if (data[clientId]) {
      delete data[clientId][key];
      if (!Object.keys(data[clientId]).length) delete data[clientId];
      writeSpecial(data);
    }
    el("specialValue").value = "";
    el("specialRateMessage").textContent = "Special rate removed. Standard rate will apply.";
    renderSpecialRows();
    if (selectedClient() && selectedClient().id === clientId) applyInvoiceRate();
  }
  function renderSpecialRows() {
    var body = el("specialRateRows");
    if (!body) return;
    var data = readSpecial(), clients = dbNow().clients, rates = dbNow().rates, rows = [];
    Object.keys(data).forEach(function(id) {
      var client = clients.find(function(c){return c.id===id;});
      Object.keys(data[id] || {}).forEach(function(key) {
        var service = rates.find(function(r){return safeText(r.name).trim().toLowerCase()===key;});
        rows.push('<tr><td>'+escapeHtml(client ? client.name : "Unknown customer")+'</td><td>'+escapeHtml(service ? service.name : key)+'</td><td>₹'+Number(data[id][key]).toFixed(2)+'</td><td><button type="button" class="secondary" data-special-remove="'+escapeHtml(id)+'" data-special-key="'+escapeHtml(key)+'">Remove</button></td></tr>');
      });
    });
    body.innerHTML = rows.join("") || '<tr><td colspan="4">No special rates saved.</td></tr>';
    body.querySelectorAll("[data-special-remove]").forEach(function(btn) {
      btn.addEventListener("click", function() {
        var d=readSpecial(), id=btn.getAttribute("data-special-remove"), key=btn.getAttribute("data-special-key");
        if (d[id]) { delete d[id][key]; if(!Object.keys(d[id]).length) delete d[id]; writeSpecial(d); }
        renderSpecialRows(); loadSpecialValue(); applyInvoiceRate();
      });
    });
  }
  function escapeHtml(v) {
    return safeText(v).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];});
  }
  function nextUnusedInvoiceNo() {
    var invoices = dbNow().invoices, n = 1, used = {};
    invoices.forEach(function(x){used[safeText(x.no).trim().toLowerCase()]=true;});
    while (used[("SSE-"+String(n).padStart(4,"0")).toLowerCase()]) n++;
    return "SSE-"+String(n).padStart(4,"0");
  }
  function installSafeOverrides() {
    if (typeof window.pickRate === "function") {
      var oldPick = window.pickRate;
      window.pickRate = function(){ oldPick(); applyInvoiceRate(); };
    }
    if (typeof window.fillClient === "function") {
      var oldFill = window.fillClient;
      window.fillClient = function(){
        oldFill();
        if (el("invItem")) el("invItem").value = "";
        if (el("invRate")) el("invRate").value = "";
      };
    }
    if (typeof window.addItem === "function") {
      var oldAdd = window.addItem;
      window.addItem = function(){
        applyInvoiceRate();
        var beforeItems = (typeof cart !== "undefined" && Array.isArray(cart)) ? cart.length : 0;
        oldAdd();
        var items = (typeof cart !== "undefined") ? cart : [];
        if (Array.isArray(items) && items.length > beforeItems) {
          var last = items[items.length-1];
          last.rate = Math.round((Number(last.rate)||0)*100)/100;
          last.amount = Math.round(((Number(last.qty)||0)*(Number(last.rate)||0)+Number.EPSILON)*100)/100;
          if (typeof window.renderCart === "function") window.renderCart();
          if (el("invItem")) el("invItem").value = "";
          if (el("invRate")) el("invRate").value = "";
          if (el("invQty")) el("invQty").value = "1";
        }
      };
    }
    if (typeof window.saveInvoice === "function") {
      var oldSave = window.saveInvoice;
      window.saveInvoice = function(){
        var no = el("invNo") ? el("invNo").value.trim().toLowerCase() : "";
        if (!no) { alert("Please enter an invoice number."); return; }
        if (dbNow().invoices.some(function(x){return safeText(x.no).trim().toLowerCase()===no;})) {
          alert("This invoice number already exists. Please use a different number.");
          if (el("invNo")) el("invNo").focus();
          return;
        }
        var beforeCount = dbNow().invoices.length;
        oldSave();
        if (dbNow().invoices.length > beforeCount && typeof window.clearInvoice === "function") {
          window.clearInvoice();
        }
      };
    }
    if (typeof window.clearInvoice === "function") {
      var oldClear = window.clearInvoice;
      window.clearInvoice = function(){
        oldClear();
        if (el("invDate")) el("invDate").value = localDate();
        if (el("invNo")) el("invNo").value = nextUnusedInvoiceNo();
        if (el("invClient")) el("invClient").value = "";
        if (el("invItem")) el("invItem").value = "";
        if (el("invQty")) el("invQty").value = "1";
        if (el("invRate")) el("invRate").value = "";
        if (typeof window.fillClient === "function") window.fillClient();
      };
    }
    if (el("invNo")) el("invNo").value = nextUnusedInvoiceNo();
    if (el("invDate")) el("invDate").value = localDate();
    if (typeof window.saveRate === "function") {
      var oldRate = window.saveRate;
      window.saveRate = function(){ oldRate(); refreshSpecialOptions(); };
    }
    if (typeof window.delRate === "function") {
      var oldDelRate = window.delRate;
      window.delRate = function(i){ oldDelRate(i); refreshSpecialOptions(); };
    }
    if (typeof window.saveClient === "function") {
      var oldClient = window.saveClient;
      window.saveClient = function(){ oldClient(); refreshSpecialOptions(); };
    }
    if (typeof window.delClient === "function") {
      var oldDelClient = window.delClient;
      window.delClient = function(id){ oldDelClient(id); refreshSpecialOptions(); };
    }
  }
  function installBackupOverrides() {
    if (typeof window.exportBackup === "function") {
      window.exportBackup = function() {
        var payload = {
          app: "SSE BILLING",
          version: 2,
          exported: new Date().toISOString(),
          data: dbNow(),
          specialRates: readSpecial()
        };
        var blob = new Blob([JSON.stringify(payload, null, 2)], {type:"application/json"});
        var a = document.createElement("a");
        var url = URL.createObjectURL(blob);
        a.href = url;
        a.download = "SSE-BILLING-Backup-" + localDate() + ".json";
        document.body.appendChild(a); a.click(); a.remove();
        setTimeout(function(){URL.revokeObjectURL(url);},1000);
      };
    }
    window.importBackup = function(event) {
      var file = event && event.target && event.target.files && event.target.files[0];
      if (!file) return;
      var reader = new FileReader();
      reader.onload = function() {
        try {
          var parsed = JSON.parse(reader.result);
          var incoming = parsed && parsed.data;
          if (!incoming || !Array.isArray(incoming.clients) ||
              !Array.isArray(incoming.rates) || !Array.isArray(incoming.invoices)) {
            throw new Error("Backup file is incomplete or invalid.");
          }
          if (!confirm("Restoring this backup will replace the data currently saved in this browser. Continue?")) return;
          db = { clients: incoming.clients, rates: incoming.rates, invoices: incoming.invoices };
          if (parsed.specialRates && typeof parsed.specialRates === "object" && !Array.isArray(parsed.specialRates)) {
            writeSpecial(parsed.specialRates);
          } else {
            writeSpecial({});
          }
          save();
          refreshSpecialOptions();
          var msg = el("backupMsg");
          if (msg) { msg.textContent = "Backup restored and checked successfully."; msg.classList.remove("hidden"); }
        } catch (err) {
          alert("Backup restore failed: " + err.message);
        } finally {
          if (event.target) event.target.value = "";
        }
      };
      reader.onerror = function(){ alert("Could not read the selected backup file."); };
      reader.readAsText(file);
    };
  }
  function init() {
    addSpecialRateCard();
    installSafeOverrides();
    installBackupOverrides();
    if (el("invDate")) el("invDate").value = localDate();
    if (el("invNo")) el("invNo").value = nextUnusedInvoiceNo();
    if (el("invClient")) el("invClient").addEventListener("change", applyInvoiceRate);
    if (el("invItem")) el("invItem").addEventListener("change", applyInvoiceRate);
    var oldRender = window.renderAll;
    if (typeof oldRender === "function") {
      window.renderAll = function(){ oldRender(); refreshSpecialOptions(); };
    }
    refreshSpecialOptions();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();