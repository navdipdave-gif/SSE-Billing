from pathlib import Path
files=list(Path("project").rglob("app/src/main/assets/index.html"))
if len(files)!=1: raise SystemExit("Expected one app HTML file, found "+str(len(files)))
p=files[0]; s=p.read_text()
def rep(old,new,label):
 global s
 old=old.replace("\\`","`").replace("\\${","${")
 new=new.replace("\\`","`").replace("\\${","${")
 if old not in s: raise SystemExit("Patch anchor missing: "+label)
 s=s.replace(old,new,1)
rep('''<div class="table-wrap">
<table class="matrix-table" id="rateMatrixTable"></table>
</div>
</div>
<!-- SAVED CLIENTS DIRECTORY PANEL -->''','''<div class="table-wrap">
<table class="matrix-table" id="rateMatrixTable"></table>
</div>
<div class="customer-rate-panel" style="margin-top:22px;padding:16px;border:1px solid #dbe3ef;border-radius:14px;background:#f8faff;">
  <h3>Customer-Wise Special Rate List</h3>
  <p class="helper-text">Set different testing rates for each customer. If a customer has no special rate for an item, the standard Rate Master rate will apply.</p>
  <div class="toolbar-row" style="align-items:center;">
    <select id="customerRateClient" onchange="renderCustomerRateTable()" style="max-width:360px;"><option value="">-- Select Customer --</option></select>
    <button class="btn btn-primary btn-sm" type="button" onclick="saveCustomerRateTable()">Save Customer Rates</button>
    <button class="btn btn-secondary btn-sm" type="button" onclick="copyStandardRatesToCustomer()">Copy Standard Rates</button>
  </div>
  <div class="table-wrap"><table class="matrix-table" id="customerRateMatrixTable"></table></div>
  <div class="helper-text" id="customerRateStatus" aria-live="polite"></div>
</div>
</div>
<!-- SAVED CLIENTS DIRECTORY PANEL -->''',"customer rate UI")
rep('''  function getRateFor(testType, material) {
    const t = (testType || "").trim().toUpperCase();
    const m = (material || "").trim().toUpperCase();
    if (rateMatrix[t] && rateMatrix[t][m] !== undefined) {
      return Number(rateMatrix[t][m]) || 0;
    }
    return 0;
  }''','''  function getActiveCustomerRecord() {
    const selectedId = document.getElementById("clientDropdown")?.value || "";
    const name = (document.getElementById("clientName")?.value || "").trim().toLowerCase();
    const clients = getSavedClients();
    return (name && clients.find(c => (c.name || "").trim().toLowerCase() === name)) ||
      (selectedId && clients.find(c => c.id === selectedId)) || null;
  }
  function getRateFor(testType, material) {
    const t = (testType || "").trim().toUpperCase(), m = (material || "").trim().toUpperCase();
    const client = getActiveCustomerRecord(), custom = client && client.rateMatrix && client.rateMatrix[t];
    if (custom && custom[m] !== undefined && custom[m] !== "") return Number(custom[m]) || 0;
    if (rateMatrix[t] && rateMatrix[t][m] !== undefined) return Number(rateMatrix[t][m]) || 0;
    return 0;
  }
  function refreshCustomerRateClientDropdown(selectedId = "") {
    const sel = document.getElementById("customerRateClient"); if (!sel) return;
    sel.innerHTML = '<option value="">-- Select Customer --</option>';
    getSavedClients().forEach(c => { const o=document.createElement("option");o.value=c.id;o.textContent=c.name;sel.appendChild(o); });
    if (selectedId) sel.value=selectedId;
    renderCustomerRateTable();
  }
  function renderCustomerRateTable() {
    const table=document.getElementById("customerRateMatrixTable"); if(!table)return;
    const id=document.getElementById("customerRateClient")?.value||"", client=getSavedClients().find(c=>c.id===id);
    if(!client){table.innerHTML='<tbody><tr><td>Select a customer to manage special rates.</td></tr></tbody>';return;}
    const custom=client.rateMatrix||{};
    let html='<thead><tr><th>Test Type</th>'+materialsList.map(m=>'<th>'+m+' (₹)</th>').join('')+'</tr></thead><tbody>';
    Object.keys(rateMatrix).forEach(t=>{html+='<tr><td><strong>'+t+'</strong></td>';materialsList.forEach(m=>{
      const v=custom[t]&&custom[t][m]!==undefined?custom[t][m]:(rateMatrix[t]?.[m]??0);
      html+='<td><input type="number" min="0" step="0.01" data-test="'+t+'" data-material="'+m+'" value="'+(Number(v)||0)+'" /></td>';
    });html+='</tr>';});
    table.innerHTML=html+'</tbody>';
  }
  function saveCustomerRateTable() {
    const id=document.getElementById("customerRateClient")?.value||"", clients=getSavedClients(), client=clients.find(c=>c.id===id);
    if(!client){alert("Please select a customer first.");return;}
    const matrix={};
    document.querySelectorAll('#customerRateMatrixTable input[data-test]').forEach(input=>{
      const t=input.dataset.test,m=input.dataset.material;if(!matrix[t])matrix[t]={};matrix[t][m]=Math.max(0,Number(input.value)||0);
    });
    client.rateMatrix=matrix;setSavedClients(clients);
    document.getElementById("customerRateStatus").innerText="Special rates saved for "+client.name+".";
    if((document.getElementById("clientName").value||"").trim().toLowerCase()===client.name.toLowerCase()){
      items.forEach(item=>{const r=getRateFor(item.testType,item.material);if(r>0)item.rate=r;});renderEntryRows();renderInvoice();
    }
    renderClientsTable();
  }
  function copyStandardRatesToCustomer() {
    const id=document.getElementById("customerRateClient")?.value||"",clients=getSavedClients(),client=clients.find(c=>c.id===id);
    if(!client){alert("Please select a customer first.");return;}
    if(!confirm("Copy standard rates to "+client.name+"?"))return;
    client.rateMatrix=JSON.parse(JSON.stringify(rateMatrix));setSavedClients(clients);renderCustomerRateTable();
    document.getElementById("customerRateStatus").innerText="Standard rates copied for "+client.name+". You can now edit them and save.";
  }''',"rate editor and logic")
rep('''      email
    };''','''      email,
      rateMatrix: existingIndex >= 0 ? clients[existingIndex].rateMatrix : undefined
    };''',"preserve customer rates")
rep('''    refreshClientDropdown(clientRecord.id);
    renderClientsTable();''','''    refreshClientDropdown(clientRecord.id);
    refreshCustomerRateClientDropdown(clientRecord.id);
    renderClientsTable();''',"refresh on save")
rep('''    refreshClientDropdown("");
    renderClientsTable();''','''    refreshClientDropdown("");
    refreshCustomerRateClientDropdown("");
    renderClientsTable();''',"refresh on delete")
rep('''    autoDetectTaxMode();
    renderInvoice();
    document.getElementById("saveStatus").innerText = \`Loaded client "\${found.name}".\`;''','''    autoDetectTaxMode();
    items.forEach(item=>{const r=getRateFor(item.testType,item.material);if(r>0)item.rate=r;});
    renderEntryRows();renderInvoice();
    document.getElementById("saveStatus").innerText = \`Loaded client "\${found.name}".\`;''',"apply selected client rates")
rep('''    autoDetectTaxMode();
    renderInvoice();
    document.getElementById("saveStatus").innerText = \`Selected "\${found.name}".\`;''','''    autoDetectTaxMode();
    items.forEach(item=>{const r=getRateFor(item.testType,item.material);if(r>0)item.rate=r;});
    renderEntryRows();renderInvoice();
    document.getElementById("saveStatus").innerText = \`Selected "\${found.name}".\`;''',"apply directory client rates")
rep('''      rateMatrix: rateMatrix
    };''','''      rateMatrix: rateMatrix,
      advanced: {
        jobs: JSON.parse(localStorage.getItem("sse_adv_jobs_v1") || "[]"),
        payments: JSON.parse(localStorage.getItem("sse_adv_payments_v1") || "[]"),
        expenses: JSON.parse(localStorage.getItem("sse_adv_expenses_v1") || "[]")
      }
    };''',"include advanced backup")
rep('''        document.getElementById("saveStatus").innerText = \`Imported \${importedInvoices.length} record(s) and \${importedClients.length} client(s).\`;''','''        if(parsed.advanced&&typeof parsed.advanced==="object"){
          ["jobs","payments","expenses"].forEach(k=>{if(Array.isArray(parsed.advanced[k]))localStorage.setItem("sse_adv_"+k+"_v1",JSON.stringify(parsed.advanced[k]));});
          if(typeof window.advRenderAll==="function")window.advRenderAll();
        }
        document.getElementById("saveStatus").innerText = \`Imported \${importedInvoices.length} record(s) and \${importedClients.length} client(s).\`;''',"restore advanced backup")
rep('''          refreshClientDropdown(document.getElementById("clientDropdown").value);
          renderClientsTable();''','''          refreshClientDropdown(document.getElementById("clientDropdown").value);
          refreshCustomerRateClientDropdown(document.getElementById("customerRateClient")?.value || "");
          renderClientsTable();''',"refresh after import")
rep('''  refreshClientDropdown("GMRTS PRIVATE LIMITED");
  renderClientsTable();''','''  refreshClientDropdown("GMRTS PRIVATE LIMITED");
  refreshCustomerRateClientDropdown("GMRTS PRIVATE LIMITED");
  renderClientsTable();''',"initialize customer rates")
rep('''<!-- QUOTATION TERMS (VISIBLE IN QUOTATION MODE) -->
<div id="quotationTermsWrap" style="display:none; margin-bottom: 12px;">
<label>Quotation Terms &amp; Validity Note</label>
<textarea id="quotationTerms" oninput="renderInvoice()">1. Rates are valid for 30 days from quotation date.
2. GST @ 18% extra as applicable.
3. Sample pickup/delivery at client scope unless agreed otherwise.</textarea>
</div>''','''<!-- TERMS & CONDITIONS FOR INVOICE AND QUOTATION -->
<div id="quotationTermsWrap" style="display:block; margin-bottom: 12px;">
<label>Terms &amp; Conditions</label>
<textarea id="quotationTerms" oninput="renderInvoice()">1. Payment shall be made as per agreed terms.
2. Any discrepancy in this invoice must be reported within 7 days.
3. Additional work or services not listed above will be charged separately.
4. Applicable taxes, if any, will be charged as per prevailing rules.</textarea>
</div>''',"invoice terms editor")
rep('''document.getElementById("quotationTermsWrap").style.display = isQuo ? "block" : "none";
    document.getElementById("outTermsRow").style.display = isQuo ? "block" : "none";''','''document.getElementById("quotationTermsWrap").style.display = "block";
    document.getElementById("outTermsRow").style.display = "block";''',"show terms on invoices and quotations")
rep('''document.getElementById("quotationTermsWrap").style.display = "none";
    document.getElementById("outTermsRow").style.display = "none";''','''document.getElementById("quotationTermsWrap").style.display = "block";
    document.getElementById("outTermsRow").style.display = "block";''',"keep terms after quotation conversion")

# Mobile invoice preview: keep an A4-sized page, fit it to the phone viewport,
# and provide explicit zoom controls without changing the exported A4 PDF.
rep('''</head>''','''<style id="sse-invoice-mobile-preview">
.invoice-wrapper{max-width:100%;overflow:auto!important;-webkit-overflow-scrolling:touch;overscroll-behavior:contain}
#invoice-box{transform-origin:top left}
.invoice-preview-controls{display:flex;align-items:center;justify-content:center;gap:8px;flex-wrap:wrap;margin:0 auto 10px;padding:8px;background:#f8fafc;border:1px solid #dbe3ef;border-radius:12px;max-width:900px}
.invoice-preview-controls button{min-width:48px;padding:9px 14px}
#sseInvoiceZoomLabel{min-width:95px;text-align:center;font-size:13px;font-weight:600;color:#334155}
@media(max-width:700px){.invoice-wrapper{padding:8px!important}#invoice-box{margin-left:0!important;margin-right:0!important}.invoice-preview-controls{position:sticky;top:0;z-index:8}.invoice-preview-controls button{min-height:42px}}
@media print{.invoice-preview-controls{display:none!important}#invoice-box{zoom:1!important;transform:none!important}}
</style></head>''',"mobile A4 preview styles")
rep('''<div class="preview-banner no-print"><span>A4 Print &amp; PDF Preview</span><span>Standard ISO 210mm × 297mm</span></div>''','''<div class="preview-banner no-print"><span>A4 Print &amp; PDF Preview</span><span>Standard ISO 210mm × 297mm</span></div>
<div class="invoice-preview-controls no-print"><button class="btn btn-secondary" type="button" onclick="sseInvoiceZoomOut()">−</button><span id="sseInvoiceZoomLabel">Fit to Screen</span><button class="btn btn-secondary" type="button" onclick="sseInvoiceZoomIn()">+</button><button class="btn btn-primary" type="button" onclick="sseInvoiceFitPreview()">Fit</button></div>''',"invoice preview zoom controls")
rep('''<div class="bank-details">
<strong>Bank Details:</strong><br/>
          Bank Name : Union Bank of India<br/>
          Account Number : 775301010050834<br/>
          IFSC Code : UBIN0577537
        </div>''','''<div class="bank-details" id="outBankDetails" style="display:none"></div>''',"remove old hard-coded bank details")
rep('''</body>''','''<script id="sse-invoice-mobile-preview-js">
(function(){
  var zoom=1;
  function box(){return document.getElementById("invoice-box");}
  function viewport(){return document.querySelector(".invoice-wrapper");}
  function apply(){
    var p=box(),v=viewport(),label=document.getElementById("sseInvoiceZoomLabel");
    if(!p||!v)return;
    p.style.width="210mm";p.style.maxWidth="none";p.style.zoom=String(zoom);
    var base=p.offsetWidth||794,shown=base*zoom;
    p.style.marginLeft=Math.max(0,(v.clientWidth-shown)/2)+"px";
    if(label)label.textContent=Math.round(zoom*100)+"%";
  }
  window.sseInvoiceFitPreview=function(){
    var p=box(),v=viewport();if(!p||!v)return;
    p.style.zoom="1";p.style.width="210mm";p.style.maxWidth="none";
    var w=p.offsetWidth||794;
    zoom=Math.min(1,Math.max(.35,(v.clientWidth-18)/w));apply();
  };
  window.sseInvoiceZoomIn=function(){zoom=Math.min(2,Math.round((zoom+.1)*100)/100);apply();};
  window.sseInvoiceZoomOut=function(){zoom=Math.max(.35,Math.round((zoom-.1)*100)/100);apply();};
  window.addEventListener("resize",function(){if(viewport()&&viewport().offsetWidth)sseInvoiceFitPreview();});
  if(typeof window.sseNavigate==="function"){
    var oldNavigate=window.sseNavigate;
    window.sseNavigate=function(route){oldNavigate.apply(this,arguments);if(route==="billing")setTimeout(sseInvoiceFitPreview,120);};
  }
  if(typeof window.downloadPDF==="function"&&!window.__ssePdfZoomWrapped){
    window.downloadPDF=function(){
      var p=box();if(p)p.style.zoom="1";
      var worker=html2pdf().set(getPdfOptions()).from(p).save();
      return worker.then(function(){apply();},function(err){apply();throw err;});
    };
    window.__ssePdfZoomWrapped=true;
  }
  if(typeof window.shareWhatsApp==="function"&&!window.__sseShareZoomWrapped){
    var oldShare=window.shareWhatsApp;
    window.shareWhatsApp=async function(){var p=box();if(p)p.style.zoom="1";try{return await oldShare.apply(this,arguments);}finally{apply();}};
    window.__sseShareZoomWrapped=true;
  }
  document.addEventListener("DOMContentLoaded",function(){setTimeout(sseInvoiceFitPreview,180);});
})();
</script></body>''',"mobile invoice preview zoom logic")

# Provide the same local-only bank settings on Android, and include them in
# the existing full backup/restore payload. Empty fields stay hidden on invoices.
rep(''' {id:'data',title:'Backup & Data Tools',icon:'⬡',desc:'Export, restore and protect data'}''',''' {id:'settings',title:'Business Settings',icon:'⚙',desc:'Invoice bank and payment details'},
 {id:'data',title:'Backup & Data Tools',icon:'⬡',desc:'Export, restore and protect data'}''',"add business settings route")
rep('''</div>
<script>
(function(){
 const K={jobs:''','''<div class="card no-print adv-section" id="page-settings"><div class="sse-page-top"><button class="sse-back" onclick='sseNavigate("home")' type="button">← Home</button><span class="sse-page-caption">SSE BILLING / Business Settings</span></div>
<h3>Invoice Payment Details</h3>
<p class="adv-muted">Enter your bank details once. Only filled fields will appear on new invoice and quotation prints. Details stay on this device.</p>
<div class="form-grid" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px">
<label>Bank Name<input id="sseMobileBankName" type="text"></label>
<label>Account Holder Name<input id="sseMobileBankHolder" type="text"></label>
<label>Account Number<input id="sseMobileBankAccount" type="text" inputmode="numeric"></label>
<label>IFSC Code<input id="sseMobileBankIfsc" type="text" autocapitalize="characters"></label>
<label>Branch Name<input id="sseMobileBankBranch" type="text"></label>
<label>UPI ID (optional)<input id="sseMobileBankUpi" type="text"></label>
</div>
<label>Payment QR Image (optional, PNG/JPG/WebP, max 500 KB)<input id="sseMobileBankQr" type="file" accept="image/png,image/jpeg,image/webp"></label>
<div id="sseMobileBankQrPreview"></div>
<div class="button-row"><button class="btn btn-primary" type="button" onclick="sseSaveMobileBankDetails()">Save Bank Details</button><button class="btn btn-secondary" type="button" onclick="sseRemoveMobileBankQr()">Remove QR</button></div>
<div class="status-note" id="sseMobileBankMessage"></div>
</div>
</div>
<script>
(function(){
 const K={jobs:''',"add local bank settings panel")
rep('''</script></body>''','''</script>
<script id="sse-mobile-bank-settings">
(function(){
 const KEY="sse_business_bank_details_v1";
 const el=id=>document.getElementById(id);
 const esc=s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
 function read(){try{return JSON.parse(localStorage.getItem(KEY)||"{}")||{}}catch(e){return{}}}
 function write(d){localStorage.setItem(KEY,JSON.stringify(d))}
 function fill(){
  const d=read();
  [["sseMobileBankName","bankName"],["sseMobileBankHolder","accountHolder"],["sseMobileBankAccount","accountNumber"],["sseMobileBankIfsc","ifsc"],["sseMobileBankBranch","branch"],["sseMobileBankUpi","upiId"]].forEach(x=>{if(el(x[0]))el(x[0]).value=d[x[1]]||""});
  const p=el("sseMobileBankQrPreview");if(p)p.innerHTML=d.qrData?'<img alt="Payment QR preview" style="max-width:150px;max-height:150px" src="'+d.qrData+'">':"";
 }
 function render(){
  const out=el("outBankDetails");if(!out)return;
  const d=read(),lines=[];
  [["Bank Name",d.bankName],["Account Holder",d.accountHolder],["Account Number",d.accountNumber],["IFSC Code",d.ifsc],["Branch",d.branch],["UPI ID",d.upiId]].forEach(x=>{if(String(x[1]||"").trim())lines.push("<div><b>"+x[0]+":</b> "+esc(x[1])+"</div>")});
  out.innerHTML=(lines.length?"<b>Bank Details:</b>"+lines.join(""):"")+(d.qrData?'<div style="margin-top:6px"><img alt="Payment QR" style="max-width:110px;max-height:110px" src="'+d.qrData+'"></div>':"");
  out.style.display=(lines.length||d.qrData)?"block":"none";
 }
 window.sseSaveMobileBankDetails=function(){
  const d=read();
  d.bankName=el("sseMobileBankName").value.trim();d.accountHolder=el("sseMobileBankHolder").value.trim();
  d.accountNumber=el("sseMobileBankAccount").value.trim();d.ifsc=el("sseMobileBankIfsc").value.trim().toUpperCase();
  d.branch=el("sseMobileBankBranch").value.trim();d.upiId=el("sseMobileBankUpi").value.trim();
  write(d);render();el("sseMobileBankMessage").textContent="Bank details saved on this device.";
 };
 window.sseRemoveMobileBankQr=function(){const d=read();delete d.qrData;write(d);fill();render();if(el("sseMobileBankMessage"))el("sseMobileBankMessage").textContent="QR image removed.";};
 if(el("sseMobileBankQr"))el("sseMobileBankQr").addEventListener("change",function(){
  const file=this.files&&this.files[0];if(!file)return;
  if(file.size>512000){alert("Please choose an image smaller than 500 KB.");this.value="";return;}
  if(!/^image\/(png|jpeg|webp)$/.test(file.type)){alert("Please choose a PNG, JPG or WebP image.");this.value="";return;}
  const reader=new FileReader();reader.onload=function(){const d=read();d.qrData=String(reader.result);write(d);fill();render();if(el("sseMobileBankMessage"))el("sseMobileBankMessage").textContent="QR image saved on this device.";};reader.readAsDataURL(file);
 });
 if(typeof window.renderInvoice==="function"&&!window.__sseMobileBankRenderWrapped){
  const old=window.renderInvoice;window.renderInvoice=function(){const result=old.apply(this,arguments);render();return result;};window.__sseMobileBankRenderWrapped=true;
 }
 if(typeof window.buildBackupPayload==="function"&&!window.__sseMobileBankBackupWrapped){
  const old=window.buildBackupPayload;window.buildBackupPayload=function(){const payload=old.apply(this,arguments);payload.bankDetails=read();return payload;};window.__sseMobileBankBackupWrapped=true;
 }
 if(typeof window.applyBackupPayload==="function"&&!window.__sseMobileBankRestoreWrapped){
  const old=window.applyBackupPayload;window.applyBackupPayload=function(payload){const result=old.apply(this,arguments);if(payload&&payload.bankDetails&&typeof payload.bankDetails==="object")write(payload.bankDetails);fill();render();return result;};window.__sseMobileBankRestoreWrapped=true;
 }
 fill();render();
})();
</script></body>''',"mobile bank settings logic and backup support")
p.write_text(s)
p.write_text(s)
p.write_text(s)
gradle_files=list(Path("project").rglob("app/build.gradle"))
if len(gradle_files)!=1: raise SystemExit("Expected one app/build.gradle, found "+str(len(gradle_files)))
g=gradle_files[0]; gs=g.read_text()
import re
if not re.search(r'versionCode\s+\d+', gs): raise SystemExit('Version code anchor missing')
if not re.search(r'versionName\s+[\'\"](?:20|21|22|23|24)\.0[\'\"]', gs): raise SystemExit('Version name anchor missing')
gs=re.sub(r'versionCode\s+\d+', 'versionCode 25', gs, count=1)
gs=re.sub(r'versionName\s+[\'\"](?:20|21|22|23|24)\.0[\'\"]', "versionName '25.0'", gs, count=1)
g.write_text(gs)
print("Patched",p,"bytes",p.stat().st_size)


# Fix Customer Directory: provide an actual visible add-client form on that page.
client_form = r"""
<div id="directoryClientForm" class="card" style="display:none;margin:14px 0;padding:18px;border:1px solid #dbe3ef;background:#f8faff;">
  <h3 style="margin-top:0;">Add New Client</h3>
  <div class="form-grid" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;">
    <label>Client Name *<input id="dirClientName" type="text" placeholder="Enter client name" style="width:100%;"></label>
    <label>GSTIN<input id="dirClientGst" type="text" placeholder="GSTIN" style="width:100%;"></label>
    <label>Phone<input id="dirClientPhone" type="tel" placeholder="Phone number" style="width:100%;"></label>
    <label>Email<input id="dirClientEmail" type="email" placeholder="Email address" style="width:100%;"></label>
    <label style="grid-column:1/-1;">Address<textarea id="dirClientAddress" rows="2" placeholder="Full address" style="width:100%;"></textarea></label>
  </div>
  <div style="display:flex;gap:8px;margin-top:14px;flex-wrap:wrap;">
    <button class="btn btn-save" type="button" onclick="saveDirectoryClient()">Save Client</button>
    <button class="btn btn-secondary" type="button" onclick="closeDirectoryClientForm()">Cancel</button>
  </div>
  <div id="dirClientStatus" class="status-note" aria-live="polite"></div>
</div>
"""
old_button = '<button class="btn btn-secondary btn-sm" onclick="clearClientFieldsForNew()" type="button">+ Add New Client</button>'
new_button = '<button class="btn btn-secondary btn-sm" onclick="openDirectoryClientForm()" type="button">+ Add New Client</button>'
if old_button not in s:
    raise SystemExit("Customer Directory Add button anchor missing")
s = s.replace(old_button, new_button, 1)
anchor = '</div>\n<div class="table-wrap">\n<table class="saved-table">'
if anchor not in s:
    raise SystemExit("Customer Directory form insertion anchor missing")
s = s.replace(anchor, '</div>\n' + client_form + '\n<div class="table-wrap">\n<table class="saved-table">', 1)
functions = r"""
  function openDirectoryClientForm() {
    const panel = document.getElementById("directoryClientForm");
    if (!panel) return;
    panel.style.display = "block";
    ["dirClientName","dirClientGst","dirClientPhone","dirClientEmail","dirClientAddress"].forEach(id => {
      const el = document.getElementById(id); if (el) el.value = "";
    });
    document.getElementById("dirClientStatus").innerText = "";
    document.getElementById("dirClientName").focus();
    panel.scrollIntoView({behavior:"smooth", block:"nearest"});
  }
  function closeDirectoryClientForm() {
    const panel = document.getElementById("directoryClientForm");
    if (panel) panel.style.display = "none";
  }
  function saveDirectoryClient() {
    const name = document.getElementById("dirClientName").value.trim();
    if (!name) {
      document.getElementById("dirClientStatus").innerText = "Please enter Client Name.";
      document.getElementById("dirClientName").focus();
      return;
    }
    const clients = getSavedClients();
    const gst = document.getElementById("dirClientGst").value.trim().toUpperCase();
    const address = document.getElementById("dirClientAddress").value.trim();
    const phone = document.getElementById("dirClientPhone").value.trim();
    const email = document.getElementById("dirClientEmail").value.trim();
    const index = clients.findIndex(c => (c.name || "").trim().toLowerCase() === name.toLowerCase());
    const old = index >= 0 ? clients[index] : null;
    const record = {id: old ? old.id : ("client-" + Date.now()), name, gst, address, phone, email,
      rateMatrix: old && old.rateMatrix ? old.rateMatrix : undefined};
    if (index >= 0) clients[index] = record; else clients.unshift(record);
    setSavedClients(clients);
    refreshClientDropdown(record.id);
    renderClientsTable();
    if (typeof refreshCustomerRateClientDropdown === "function") refreshCustomerRateClientDropdown(record.id);
    document.getElementById("dirClientStatus").innerText = "Client saved successfully.";
    closeDirectoryClientForm();
  }
"""
marker = '  function renderClientsTable() {'
if marker not in s:
    raise SystemExit("renderClientsTable function anchor missing")
s = s.replace(marker, functions + '\n' + marker, 1)
p.write_text(s)
print("Added working Add New Client form to Customer Directory.")


# Harden full backup / restore. Keep legacy invoice-only backups compatible.
backup_start = s.index("  function exportBackupJSON() {")
backup_end = s.index("\n  // --- ITEMS & INVOICE / QUOTATION RENDERING ---", backup_start)
backup_code = r'''  function safeBackupArray(key) {
    try {
      const value = JSON.parse(localStorage.getItem(key) || "[]");
      return Array.isArray(value) ? value : [];
    } catch (e) { return []; }
  }
  function safeBackupObject(key) {
    try {
      const value = JSON.parse(localStorage.getItem(key) || "{}");
      return value && typeof value === "object" && !Array.isArray(value) ? value : {};
    } catch (e) { return {}; }
  }
  function buildBackupPayload() {
    return {
      product: "SSE BILLING",
      backupVersion: 2,
      exportedAt: new Date().toISOString(),
      invoices: getSavedInvoices(),
      clients: getSavedClients(),
      materials: materialsList,
      rateMatrix: rateMatrix,
      qrPrefs: safeBackupObject(QR_PREFS_KEY),
      advanced: {
        jobs: safeBackupArray("sse_adv_jobs_v1"),
        payments: safeBackupArray("sse_adv_payments_v1"),
        expenses: safeBackupArray("sse_adv_expenses_v1")
      }
    };
  }
  function downloadBackupPayload(payload, filename) {
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    setTimeout(function() { URL.revokeObjectURL(url); }, 1500);
  }
  function exportBackupJSON() {
    downloadBackupPayload(buildBackupPayload(), "SSE_Full_Backup.json");
  }
  function applyBackupPayload(payload) {
    setSavedInvoices(payload.invoices);
    setSavedClients(payload.clients);
    materialsList = payload.materials.slice();
    rateMatrix = JSON.parse(JSON.stringify(payload.rateMatrix));
    saveMaterialsAndMatrix();
    localStorage.setItem(QR_PREFS_KEY, JSON.stringify(payload.qrPrefs || {}));
    localStorage.setItem("sse_adv_jobs_v1", JSON.stringify(payload.advanced.jobs));
    localStorage.setItem("sse_adv_payments_v1", JSON.stringify(payload.advanced.payments));
    localStorage.setItem("sse_adv_expenses_v1", JSON.stringify(payload.advanced.expenses));
    refreshQuotationMaterialDropdown();
    renderRateMatrixTable();
    refreshClientDropdown("");
    refreshCustomerRateClientDropdown("");
    renderClientsTable();
    renderSavedInvoices();
    renderSummaryReport();
    loadQrPrefs();
    if (typeof window.advRenderAll === "function") window.advRenderAll();
  }
  function importBackupJSON(event) {
    const file = event.target.files && event.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = function(e) {
      let current = null;
      try {
        const parsed = JSON.parse(e.target.result);
        if (parsed && parsed.backupVersion && Number(parsed.backupVersion) > 2) {
          throw new Error("This backup was created by a newer SSE BILLING version.");
        }
        const incoming = Array.isArray(parsed) ? { invoices: parsed } : parsed;
        if (!incoming || typeof incoming !== "object" || Array.isArray(incoming)) {
          throw new Error("Invalid backup structure.");
        }
        current = buildBackupPayload();
        const next = JSON.parse(JSON.stringify(current));
        let hasData = false;
        if (Object.prototype.hasOwnProperty.call(incoming, "invoices")) {
          if (!Array.isArray(incoming.invoices) || incoming.invoices.some(x => !x || typeof x !== "object")) throw new Error("Invalid invoice data.");
          next.invoices = incoming.invoices; hasData = true;
        }
        if (Object.prototype.hasOwnProperty.call(incoming, "clients")) {
          if (!Array.isArray(incoming.clients) || incoming.clients.some(x => !x || typeof x !== "object" || typeof x.name !== "string")) throw new Error("Invalid customer data.");
          next.clients = incoming.clients; hasData = true;
        }
        if (Object.prototype.hasOwnProperty.call(incoming, "materials")) {
          if (!Array.isArray(incoming.materials) || incoming.materials.some(x => typeof x !== "string")) throw new Error("Invalid materials data.");
          next.materials = incoming.materials; hasData = true;
        }
        if (Object.prototype.hasOwnProperty.call(incoming, "rateMatrix")) {
          if (!incoming.rateMatrix || typeof incoming.rateMatrix !== "object" || Array.isArray(incoming.rateMatrix)) throw new Error("Invalid rate data.");
          next.rateMatrix = incoming.rateMatrix; hasData = true;
        }
        if (Object.prototype.hasOwnProperty.call(incoming, "qrPrefs")) {
          if (!incoming.qrPrefs || typeof incoming.qrPrefs !== "object" || Array.isArray(incoming.qrPrefs)) throw new Error("Invalid QR settings.");
          next.qrPrefs = incoming.qrPrefs; hasData = true;
        }
        if (Object.prototype.hasOwnProperty.call(incoming, "advanced")) {
          const a = incoming.advanced;
          if (!a || !Array.isArray(a.jobs) || !Array.isArray(a.payments) || !Array.isArray(a.expenses)) throw new Error("Invalid jobs, payments or expenses data.");
          next.advanced = a; hasData = true;
        }
        if (!hasData) throw new Error("No supported SSE BILLING data was found in this file.");
        if (!confirm("Restore this backup and REPLACE the matching current data? A safety copy of current data will be downloaded first.")) return;
        downloadBackupPayload(current, "SSE_Pre_Restore_Backup.json");
        try {
          applyBackupPayload(next);
          alert("Backup restored successfully. Please keep the downloaded safety copy.");
          document.getElementById("saveStatus").innerText = "Backup restored successfully.";
        } catch (restoreError) {
          try { applyBackupPayload(current); } catch (rollbackError) {}
          throw new Error("Restore could not be completed. The app attempted to put the previous data back. Please check the safety backup file.");
        }
      } catch (err) {
        alert(err && err.message ? err.message : "Invalid JSON backup file.");
      } finally {
        event.target.value = "";
      }
    };
    reader.onerror = function() {
      alert("Could not read the selected backup file.");
      event.target.value = "";
    };
    reader.readAsText(file);
  }
'''
s = s[:backup_start] + backup_code + s[backup_end:]
p.write_text(s)
print("Added complete versioned backup/restore with QR preferences, validation, replacement semantics and pre-restore safety export.")

#!/usr/bin/env python3
from pathlib import Path
files=list(Path("project").rglob("app/src/main/assets/index.html"))
if len(files)!=1: raise SystemExit("Expected exactly one Android index.html")
p=files[0]; h=p.read_text(encoding="utf-8")
if "sse-reliability-fixes-js" in h: raise SystemExit("Reliability patch already applied")
js=r"""
<script id="sse-reliability-fixes-js">
(function(){
"use strict";
var previewOpen=false;
if(typeof window.sseNavigate==="function"){
 var originalNavigate=window.sseNavigate;
 window.sseNavigate=function(route){
  var result=originalNavigate.apply(this,arguments);
  if(route!=="billing"){
   previewOpen=false;
   var invoicePreview=document.querySelector(".invoice-wrapper");
   if(invoicePreview)invoicePreview.style.display="none";
   var previewButton=document.getElementById("sseTogglePreview");
   if(previewButton)previewButton.textContent="Show Invoice Preview";
  }
  return result;
 };
}
var style=document.createElement("style");
style.textContent=".invoice-wrapper{display:none}.sse-review{position:sticky;top:6px;z-index:20;max-height:30vh;overflow:auto;margin:8px 0;padding:10px;border:1px solid #cbd5e1;border-radius:12px;background:#f8fafc;box-shadow:0 3px 10px rgba(15,23,42,.08)}.sse-review table{width:100%;border-collapse:collapse;min-width:470px;background:white}.sse-review th,.sse-review td{border:1px solid #dbe3ef;padding:8px;font-size:13px;text-align:left}.sse-review td:nth-child(n+3),.sse-review th:nth-child(n+3){text-align:right}.sse-review-actions{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-top:10px}.sse-balance{color:#b91c1c;font-weight:bold}.sse-received{color:#15803d}";
document.head.appendChild(style);
function el(id){return document.getElementById(id)}
function itemsNow(){try{return typeof items!=="undefined"&&Array.isArray(items)?items:[]}catch(e){return[]}}
function refreshReview(){
 var body=el("sseReviewRows");if(!body)return;
 var total=0,arr=itemsNow();
 body.innerHTML=arr.map(function(x,i){var q=Number(x.qty)||0,r=Number(x.rate)||0,a=q*r;total+=a;
 var name=[x.testType||"",x.material||""].filter(Boolean).join(" / ").replace(/[&<>]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;"}[c]});
 return "<tr><td>"+(i+1)+"</td><td>"+name+"</td><td>"+q+"</td><td>"+r.toFixed(2)+"</td><td><b>"+a.toFixed(2)+"</b></td></tr>";
 }).join("")||'<tr><td colspan="5">Add an item to review its amount.</td></tr>';
 if(el("sseReviewTotal"))el("sseReviewTotal").textContent="₹ "+total.toFixed(2);
}
function setupReview(){
 if(el("sseItemReview"))return;
 var body=el("entryItemsBody");if(!body)return;
 var wrap=body.closest(".table-wrap");if(!wrap)return;
 var panel=document.createElement("div");panel.id="sseItemReview";panel.className="sse-review";
 panel.innerHTML='<b>Invoice Item Review</b><p style="margin:4px 0 10px;color:#475569;font-size:12px">Live item check: item, quantity, rate and amount stay visible while you edit rows below.</p><div class="table-wrap"><table><thead><tr><th>#</th><th>Test / Material</th><th>Qty</th><th>Rate (₹)</th><th>Amount (₹)</th></tr></thead><tbody id="sseReviewRows"></tbody><tfoot><tr><th colspan="4">Items Subtotal</th><th id="sseReviewTotal">₹ 0.00</th></tr></tfoot></table></div><div class="sse-review-actions"><button class="btn btn-primary" id="sseTogglePreview" type="button">Show Invoice Preview</button><span style="font-size:12px;color:#475569">Preview is shown only when requested.</span></div>';
 wrap.insertAdjacentElement("beforebegin",panel);
 el("sseTogglePreview").addEventListener("click",function(){
  previewOpen=!previewOpen;var box=document.querySelector(".invoice-wrapper");
  if(box)box.style.display=previewOpen?"block":"none";
  this.textContent=previewOpen?"Hide Invoice Preview":"Show Invoice Preview";
  if(previewOpen){if(typeof window.renderInvoice==="function")window.renderInvoice();setTimeout(function(){box&&box.scrollIntoView({behavior:"smooth",block:"start"})},80)}
 });
 refreshReview();
}
function reconcile(){
 if(typeof window.getSavedInvoices!=="function"||typeof window.setSavedInvoices!=="function")return;
 var inv=window.getSavedInvoices(),pay=[];
 try{pay=JSON.parse(localStorage.getItem("sse_adv_payments_v1")||"[]");if(!Array.isArray(pay))pay=[]}catch(e){}
 var changed=false;
 inv.forEach(function(x){
  var id=String(x.invNo||x.id||"").trim().toLowerCase();
  var list=pay.filter(function(y){return String(y.invoice||"").trim().toLowerCase()===id});
  if(!list.length){if(Number(x.receivedAmount||0)>0){x.receivedAmount=0;x.paymentStatus="Pending";if(x.data)x.data.paymentStatus="Pending";changed=true}return}
  var got=list.reduce(function(a,y){return a+Math.max(0,Number(y.amount)||0)},0),total=Math.max(0,Number(x.grandTotal)||0);
  var status=got<=0?"Pending":(got+0.005>=total?"Paid":"Partial");
  if(Number(x.receivedAmount||0)!==got||x.paymentStatus!==status){x.receivedAmount=got;x.paymentStatus=status;if(x.data)x.data.paymentStatus=status;changed=true}
 });
 if(changed){window.setSavedInvoices(inv);if(window.renderSavedInvoices)window.renderSavedInvoices();if(window.renderSummaryReport)window.renderSummaryReport()}
}
function decorateInvoiceTable(){
 var table=document.querySelector(".saved-table");if(!table||!table.tHead||!table.tBodies.length)return;
 var head=table.tHead.rows[0],body=table.tBodies[0];
 if(head.cells.length<9){var h1=head.insertCell(5);h1.textContent="Received";var h2=head.insertCell(6);h2.textContent="Outstanding"}
 var records=typeof window.getSavedInvoices==="function"?window.getSavedInvoices():[];
 Array.prototype.forEach.call(body.rows,function(row){
  if(row.dataset.balanceAdded==="1")return;
  var no=row.cells[1]?row.cells[1].innerText.trim():"";
  var rec=records.find(function(x){return String(x.invNo||x.id)===no})||{};
  var total=Number(rec.grandTotal)||0;
  var received=rec.receivedAmount!==undefined?Number(rec.receivedAmount):(rec.paymentStatus==="Paid"?total:0);
  var c1=row.insertCell(5);c1.className="sse-received";c1.textContent="₹ "+received.toFixed(2);
  var c2=row.insertCell(6);c2.className="sse-balance";c2.textContent="₹ "+Math.max(0,total-received).toFixed(2);
  if(row.cells[7]&&row.cells[7].innerText.trim()==="Partial")row.cells[7].innerText="Partially Paid";
  row.dataset.balanceAdded="1";
 });
}
if(typeof window.renderEntryRows==="function"){var oldRows=window.renderEntryRows;window.renderEntryRows=function(){var r=oldRows.apply(this,arguments);setupReview();refreshReview();return r}}
if(typeof window.renderInvoice==="function"){var oldInv=window.renderInvoice;window.renderInvoice=function(){var r=oldInv.apply(this,arguments);refreshReview();return r}}
if(typeof window.renderSavedInvoices==="function"){var oldSaved=window.renderSavedInvoices;window.renderSavedInvoices=function(){var r=oldSaved.apply(this,arguments);decorateInvoiceTable();return r}}
if(typeof window.saveInvoiceRecord==="function"){var oldSave=window.saveInvoiceRecord;window.saveInvoiceRecord=function(){var r=oldSave.apply(this,arguments);reconcile();if(window.renderSavedInvoices)window.renderSavedInvoices();return r}}
if(typeof window.advAddPayment==="function"){var oldAdd=window.advAddPayment;window.advAddPayment=function(){var r=oldAdd.apply(this,arguments);reconcile();if(window.renderSavedInvoices)window.renderSavedInvoices();return r}}
if(typeof window.advDeletePayment==="function"){var oldDel=window.advDeletePayment;window.advDeletePayment=function(){var r=oldDel.apply(this,arguments);reconcile();if(window.renderSavedInvoices)window.renderSavedInvoices();return r}}
if(typeof window.advRenderAll==="function"){var oldAll=window.advRenderAll;window.advRenderAll=function(){var r=oldAll.apply(this,arguments);reconcile();return r}}
setupReview();refreshReview();reconcile();decorateInvoiceTable();
})();
</script>
"""
if "</body>" not in h: raise SystemExit("HTML closing body not found")
h=h.replace("</body>",js+"\n</body>",1)
p.write_text(h,encoding="utf-8")
print("Reliability patch applied")

# Bump Android version for the live invoice-review layout update.
from pathlib import Path
_gradle = list(Path("project").rglob("app/build.gradle"))
if len(_gradle) != 1: raise SystemExit("Expected one app/build.gradle for version bump")
_gp = _gradle[0]
_gs = _gp.read_text()
if "versionCode 25" not in _gs: raise SystemExit("Expected base versionCode 25")
_gs = _gs.replace("versionCode 25", "versionCode 28", 1)
_gs = _gs.replace("versionName '25.0'", "versionName '28.0'", 1)
_gp.write_text(_gs)
print("Set Android version 27.0")

# Fix navigation for Advanced Management and place Business Settings as a
# separate page (not nested inside Backup & Data Tools).
_h = p.read_text(encoding="utf-8")
_old = '''<p class="adv-muted">This version runs in single-device / browser-local mode. Secure login, staff permissions, automatic cloud sync, multi-device sharing, and automatic WhatsApp messaging require a backend with a server, database, and verified provider credentials. A secure cloud login cannot be implemented using an HTML file alone.</p>
<div class="card no-print adv-section" id="page-settings">'''
_new = '''<p class="adv-muted">This version runs in single-device / browser-local mode. Secure login, staff permissions, automatic cloud sync, multi-device sharing, and automatic WhatsApp messaging require a backend with a server, database, and verified provider credentials. A secure cloud login cannot be implemented using an HTML file alone.</p>
</div>
<div class="card no-print adv-section" id="page-settings">'''
if _old not in _h: raise SystemExit("Settings page nesting start anchor missing")
_h = _h.replace(_old, _new, 1)
_old = '''<div class="status-note" id="sseMobileBankMessage"></div>
</div>
</div>
<script>
(function(){
 const K={jobs:'''
_new = '''<div class="status-note" id="sseMobileBankMessage"></div>
</div>
<script>
(function(){
 const K={jobs:'''
if _old not in _h: raise SystemExit("Settings page nesting end anchor missing")
_h = _h.replace(_old, _new, 1)
_old = '''<div class="adv-nav">
<a href="#advancedDashboard">Dashboard</a><a href="#labJobs">Lab Job Cards</a><a href="#clientLedger">Customer Ledger</a><a href="#expenseManager">Expenses</a><a href="#dueReminders">Due Reminders</a><a href="#dataTools">Data Tools</a>
</div>'''
_new = '''<div class="adv-nav">
<a href="#page-dashboard" onclick="sseNavigate('dashboard');return false;">Dashboard</a>
<a href="#page-jobs" onclick="sseNavigate('jobs');return false;">Lab Job Cards</a>
<a href="#page-ledger" onclick="sseNavigate('ledger');return false;">Customer Ledger</a>
<a href="#page-expenses" onclick="sseNavigate('expenses');return false;">Expenses</a>
<a href="#page-reminders" onclick="sseNavigate('reminders');return false;">Due Reminders</a>
<a href="#page-data" onclick="sseNavigate('data');return false;">Data Tools</a>
</div>'''
if _old not in _h: raise SystemExit("Advanced navigation links anchor missing")
_h = _h.replace(_old, _new, 1)
_h = _h.replace("{id:'dashboard',title:'Business Dashboard',icon:'▦',desc:'Overview of billing, collections and work'}",
                "{id:'dashboard',title:'Advanced Management',icon:'▦',desc:'Dashboard, job cards, ledger, expenses and reminders'}", 1)
_h = _h.replace('''function sseNavigate(route){
 const home=''','''function sseNavigate(route){
 if(route==='advanced') route='dashboard';
 const home=''', 1)
p.write_text(_h, encoding="utf-8")
print("Fixed Advanced Management navigation and separated Settings page.")


# Start every fresh invoice and quotation with no prefilled test rows.
# The previous sample rows were mistaken for real work and could be billed.
_h = p.read_text(encoding="utf-8")
_old = '''  let items = [
    { testType: "TENSILE", material: "MS", hsn: "998346", qty: 84, rate: 100 },
    { testType: "WELD TENSILE", material: "MS", hsn: "998346", qty: 14, rate: 120 },
    { testType: "IGC", material: "SS", hsn: "998346", qty: 13, rate: 100 },
    { testType: "IMPACT", material: "SS", hsn: "998346", qty: 4, rate: 400 },
    { testType: "IMPACT", material: "MS", hsn: "998346", qty: 11, rate: 300 },
    { testType: "WELD IMPACT", material: "MS", hsn: "998346", qty: 2, rate: 350 },
    { testType: "WIRECUT TENSILE", material: "MS", hsn: "998346", qty: 2, rate: 400 },
    { testType: "IMPACT", material: "NICKEL BASE", hsn: "998346", qty: 3, rate: 700 }
  ];'''
_new = '''  let items = [];'''
if _old not in _h: raise SystemExit("Default prefilled invoice rows anchor missing")
_h = _h.replace(_old, _new, 1)
_old = '''    items = [{ testType: "TENSILE", material: "MS", hsn: "998346", qty: 1, rate: getRateFor("TENSILE", "MS") }];
    renderEntryRows();'''
_new = '''    items = [];
    renderEntryRows();'''
if _old not in _h: raise SystemExit("New invoice default row anchor missing")
_h = _h.replace(_old, _new, 1)
p.write_text(_h, encoding="utf-8")
print("Fresh invoice and quotation forms now start with an empty item list.")
