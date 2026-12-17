/* SSE BILLING business features - GST, jobs, payments, expenses and reports */
(function () {
  "use strict";
  function byId(id){return document.getElementById(id);}
  function data(){return db;}
  function esc(v){return String(v==null?"":v).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];});}
  function num(v){var n=Number(v);return Number.isFinite(n)?n:0;}
  function fmt(v){return "₹"+num(v).toFixed(2);}
  function today(){var d=new Date();return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0");}
  function persist(){if(typeof save==="function")save();}
  function addNav(id,label){var nav=document.querySelector("nav");if(!nav||document.querySelector('[data-tab="'+id+'"]'))return;var b=document.createElement("button");b.type="button";b.dataset.tab=id;b.textContent=label;b.addEventListener("click",function(){document.querySelectorAll("nav button").forEach(function(x){x.classList.toggle("active",x===b);});document.querySelectorAll(".panel").forEach(function(x){x.classList.toggle("active",x.id===id);});if(id==="payments")refreshPaymentInvoices();if(id==="jobs")refreshJobClients();if(id==="reports")renderReports();});nav.appendChild(b);}
  function addSection(id,title,html){if(byId(id))return;var main=document.querySelector("main"),s=document.createElement("section");s.id=id;s.className="panel";s.innerHTML='<h2>'+title+'</h2>'+html;main.appendChild(s);}
  function setupUI(){
    addNav("jobs","Job Cards");addNav("payments","Payments");addNav("expenses","Expenses");addNav("reports","Reports");
    addSection("jobs","Job Cards",'<div class="card"><h3>Create / Update Job Card</h3><div class="grid"><label>Job Number<input id="jobNo" placeholder="Auto generated"></label><label>Date<input id="jobDate" type="date"></label><label>Customer<select id="jobClient"></select></label><label>Service / Test<input id="jobService" placeholder="Work description"></label><label>Amount (₹)<input id="jobAmount" type="number" min="0" step="0.01"></label><label>Status<select id="jobStatus"><option>Received</option><option>In Progress</option><option>Ready</option><option>Delivered</option><option>Cancelled</option></select></label></div><label>Notes<textarea id="jobNotes" rows="2"></textarea></label><button class="primary" id="saveJob">Save Job Card</button><button class="secondary" id="clearJob">Clear</button></div><div class="card"><div class="tablewrap"><table><thead><tr><th>Job No.</th><th>Date</th><th>Customer</th><th>Service</th><th>Amount</th><th>Status</th><th>Action</th></tr></thead><tbody id="jobsRows"></tbody></table></div></div>');
    addSection("payments","Payments",'<div class="card"><h3>Record Customer Payment</h3><div class="grid"><label>Invoice<select id="paymentInvoice"></select></label><label>Date<input id="paymentDate" type="date"></label><label>Amount Received (₹)<input id="paymentAmount" type="number" min="0.01" step="0.01"></label><label>Payment Mode<select id="paymentMode"><option>Cash</option><option>UPI</option><option>Bank Transfer</option><option>Cheque</option><option>Other</option></select></label><label>Reference / Notes<input id="paymentNote"></label></div><button class="primary" id="savePayment">Save Payment</button></div><div class="card"><div class="tablewrap"><table><thead><tr><th>Date</th><th>Invoice</th><th>Customer</th><th>Mode</th><th>Amount</th></tr></thead><tbody id="paymentsRows"></tbody></table></div></div>');
    addSection("expenses","Expenses",'<div class="card"><h3>Add Business Expense</h3><div class="grid"><label>Date<input id="expenseDate" type="date"></label><label>Category<select id="expenseCategory"><option>Travel</option><option>Material</option><option>Salary</option><option>Rent</option><option>Electricity</option><option>Repair</option><option>Office</option><option>Other</option></select></label><label>Description<input id="expenseDescription"></label><label>Amount (₹)<input id="expenseAmount" type="number" min="0.01" step="0.01"></label><label>Payment Mode<select id="expenseMode"><option>Cash</option><option>UPI</option><option>Bank Transfer</option><option>Cheque</option><option>Other</option></select></label></div><button class="primary" id="saveExpense">Save Expense</button></div><div class="card"><div class="tablewrap"><table><thead><tr><th>Date</th><th>Category</th><th>Description</th><th>Mode</th><th>Amount</th><th>Action</th></tr></thead><tbody id="expensesRows"></tbody></table></div></div>');
    addSection("reports","Reports",'<div class="card"><div class="grid"><label>From Date<input id="reportFrom" type="date"></label><label>To Date<input id="reportTo" type="date"></label></div><button class="primary" id="runReport">Generate Report</button><button class="secondary" id="printReport">Print Report</button></div><div class="grid" id="reportStats"></div><div class="card"><h3>Invoice Summary</h3><div class="tablewrap"><table><thead><tr><th>Invoice</th><th>Date</th><th>Customer</th><th>Subtotal</th><th>GST</th><th>Total</th><th>Paid</th><th>Due</th></tr></thead><tbody id="reportInvoices"></tbody></table></div></div><div class="card"><h3>Expense Summary</h3><div class="tablewrap"><table><thead><tr><th>Date</th><th>Category</th><th>Description</th><th>Amount</th></tr></thead><tbody id="reportExpenseRows"></tbody></table></div></div>');
    var invCard=document.querySelector("#newinvoice .card:nth-of-type(2)");
    if(invCard&&!byId("gstEnabled")){
      var gst=document.createElement("div");gst.className="grid";gst.innerHTML='<label><span><input id="gstEnabled" type="checkbox" style="width:auto;margin-right:7px">Apply GST</span></label><label>GST Rate (%)<select id="gstRate"><option value="0">0%</option><option value="5">5%</option><option value="12">12%</option><option value="18">18%</option><option value="28">28%</option></select></label><label>GST Type<select id="gstType"><option value="intra">Intra-state (CGST + SGST)</option><option value="inter">Inter-state (IGST)</option></select></label>';
      var heading=invCard.querySelector("h3");if(heading)heading.insertAdjacentElement("afterend",gst);else invCard.prepend(gst);
      var help=document.createElement("p");help.className="muted";help.textContent="GST is optional. Select the applicable rate and tax type for this invoice. Confirm the correct rate and place of supply before issuing a tax invoice.";gst.insertAdjacentElement("afterend",help);
    }
    if(!byId("historySearch")){
      var h=document.querySelector("#history .card");if(h){var l=document.createElement("label");l.textContent="Search invoices";var inp=document.createElement("input");inp.id="historySearch";inp.placeholder="Invoice number or customer";l.appendChild(inp);h.insertBefore(l,h.firstChild);inp.addEventListener("input",filterHistory);}
    }
    if(!byId("businessFeatureStyles")){var st=document.createElement("style");st.id="businessFeatureStyles";st.textContent=".feature-stat{background:#fff;border:1px solid #e1e7ef;border-radius:12px;padding:16px}.feature-stat b{display:block;font-size:23px;color:#1456a0;margin-top:5px}#gstEnabled{width:auto}";document.head.appendChild(st);}
    byId("jobDate").value=today();byId("paymentDate").value=today();byId("expenseDate").value=today();byId("reportFrom").value=today().slice(0,8)+"01";byId("reportTo").value=today();
    if(!Array.isArray(db.jobs))db.jobs=[];if(!Array.isArray(db.payments))db.payments=[];if(!Array.isArray(db.expenses))db.expenses=[];
    byId("saveJob").addEventListener("click",saveJob);byId("clearJob").addEventListener("click",clearJob);
    byId("savePayment").addEventListener("click",savePayment);byId("saveExpense").addEventListener("click",saveExpense);
    byId("runReport").addEventListener("click",renderReports);byId("printReport").addEventListener("click",function(){renderReports();window.print();});
    renderFeatureTables();refreshJobClients();refreshPaymentInvoices();
  }
  function refreshJobClients(){var s=byId("jobClient");if(!s)return;var old=s.value;s.innerHTML='<option value="">Select customer</option>'+db.clients.map(function(c){return '<option value="'+esc(c.id)+'">'+esc(c.name)+'</option>';}).join("");s.value=old;}
  function refreshPaymentInvoices(){var s=byId("paymentInvoice");if(!s)return;var old=s.value;s.innerHTML='<option value="">Select invoice</option>'+db.invoices.filter(function(x){return x.status!=="Cancelled";}).map(function(x){return '<option value="'+esc(x.id)+'">'+esc(x.no)+' — '+esc(x.customerName)+' — Due '+fmt(invoiceDue(x))+'</option>';}).join("");s.value=old;}
  function paidFor(inv){return db.payments.filter(function(p){return p.invoiceId===inv.id;}).reduce(function(a,p){return a+num(p.amount);},0);}
  function invoiceDue(inv){return Math.max(0,num(inv.total)-paidFor(inv));}
  function saveJob(){var client=db.clients.find(function(c){return c.id===byId("jobClient").value;});var service=byId("jobService").value.trim();if(!client||!service){alert("Select a customer and enter service / work.");return;}var id=byId("jobNo").dataset.id||String(Date.now());var no=byId("jobNo").value.trim()||("JOB-"+String(db.jobs.length+1).padStart(4,"0"));var item={id:id,no:no,date:byId("jobDate").value||today(),customerId:client.id,customerName:client.name,service:service,amount:num(byId("jobAmount").value),status:byId("jobStatus").value,notes:byId("jobNotes").value};var ix=db.jobs.findIndex(function(x){return x.id===id;});if(ix<0)db.jobs.push(item);else db.jobs[ix]=item;clearJob();persist();renderFeatureTables();}
  function clearJob(){["jobNo","jobService","jobAmount","jobNotes"].forEach(function(id){byId(id).value="";});byId("jobNo").dataset.id="";byId("jobDate").value=today();byId("jobStatus").value="Received";}
  function editJob(id){var j=db.jobs.find(function(x){return x.id===id;});if(!j)return;byId("jobNo").value=j.no;byId("jobNo").dataset.id=j.id;byId("jobDate").value=j.date;byId("jobClient").value=j.customerId;byId("jobService").value=j.service;byId("jobAmount").value=j.amount;byId("jobStatus").value=j.status;byId("jobNotes").value=j.notes||"";}
  function savePayment(){var inv=db.invoices.find(function(x){return x.id===byId("paymentInvoice").value;});var amount=num(byId("paymentAmount").value);if(!inv||inv.status==="Cancelled"||amount<=0){alert("Select an invoice and enter a payment amount greater than zero.");return;}if(amount>invoiceDue(inv)+0.005){alert("Payment is greater than the invoice's outstanding balance ("+fmt(invoiceDue(inv))+").");return;}db.payments.push({id:String(Date.now()),invoiceId:inv.id,invoiceNo:inv.no,customerName:inv.customerName,date:byId("paymentDate").value||today(),amount:Math.round(amount*100)/100,mode:byId("paymentMode").value,note:byId("paymentNote").value.trim()});byId("paymentAmount").value="";byId("paymentNote").value="";persist();renderFeatureTables();refreshPaymentInvoices();}
  function saveExpense(){var desc=byId("expenseDescription").value.trim(),amount=num(byId("expenseAmount").value);if(!desc||amount<=0){alert("Enter expense description and amount greater than zero.");return;}db.expenses.push({id:String(Date.now()),date:byId("expenseDate").value||today(),category:byId("expenseCategory").value,description:desc,amount:Math.round(amount*100)/100,mode:byId("expenseMode").value});byId("expenseDescription").value="";byId("expenseAmount").value="";persist();renderFeatureTables();}
  function renderFeatureTables(){
    if(byId("jobsRows"))byId("jobsRows").innerHTML=db.jobs.map(function(j){return '<tr><td>'+esc(j.no)+'</td><td>'+esc(j.date)+'</td><td>'+esc(j.customerName)+'</td><td>'+esc(j.service)+'</td><td>'+fmt(j.amount)+'</td><td>'+esc(j.status)+'</td><td><button class="secondary" onclick="editJobFeature(\''+esc(j.id)+'\')">Edit</button></td></tr>';}).join("")||'<tr><td colspan="7">No job cards.</td></tr>';
    if(byId("paymentsRows"))byId("paymentsRows").innerHTML=db.payments.slice().reverse().map(function(p){return '<tr><td>'+esc(p.date)+'</td><td>'+esc(p.invoiceNo)+'</td><td>'+esc(p.customerName)+'</td><td>'+esc(p.mode)+'</td><td>'+fmt(p.amount)+'</td></tr>';}).join("")||'<tr><td colspan="5">No payments recorded.</td></tr>';
    if(byId("expensesRows"))byId("expensesRows").innerHTML=db.expenses.slice().reverse().map(function(e){return '<tr><td>'+esc(e.date)+'</td><td>'+esc(e.category)+'</td><td>'+esc(e.description)+'</td><td>'+esc(e.mode)+'</td><td>'+fmt(e.amount)+'</td><td><button class="secondary" onclick="deleteExpenseFeature(\''+esc(e.id)+'\')">Delete</button></td></tr>';}).join("")||'<tr><td colspan="6">No expenses recorded.</td></tr>';
    refreshPaymentInvoices();
  }
  function deleteExpense(id){if(!confirm("Delete this expense record?"))return;db.expenses=db.expenses.filter(function(e){return e.id!==id;});persist();renderFeatureTables();}
  function filterHistory(){var q=(byId("historySearch").value||"").toLowerCase();document.querySelectorAll("#historyRows tr").forEach(function(tr){tr.style.display=tr.textContent.toLowerCase().indexOf(q)>=0?"":"none";});}
  function renderReports(){
    var from=byId("reportFrom").value||"0000-01-01",to=byId("reportTo").value||"9999-12-31";
    var invoices=db.invoices.filter(function(x){return x.date>=from&&x.date<=to&&x.status!=="Cancelled";});
    var expenses=db.expenses.filter(function(x){return x.date>=from&&x.date<=to;});
    var sales=invoices.reduce(function(a,x){return a+num(x.total);},0),subtotal=invoices.reduce(function(a,x){return a+num(x.subtotal!=null?x.subtotal:x.total);},0),tax=invoices.reduce(function(a,x){return a+num(x.taxAmount);},0),paid=invoices.reduce(function(a,x){return a+paidFor(x);},0),expenseTotal=expenses.reduce(function(a,x){return a+num(x.amount);},0),due=Math.max(0,sales-paid);
    byId("reportStats").innerHTML=[["Invoices",invoices.length],["Sales",fmt(sales)],["GST",fmt(tax)],["Received",fmt(paid)],["Outstanding",fmt(due)],["Expenses",fmt(expenseTotal)],["Cash after expenses",fmt(paid-expenseTotal)]].map(function(x){return '<div class="feature-stat">'+esc(x[0])+'<b>'+esc(x[1])+'</b></div>';}).join("");
    byId("reportInvoices").innerHTML=invoices.map(function(x){var sub=x.subtotal!=null?x.subtotal:x.total;return '<tr><td>'+esc(x.no)+'</td><td>'+esc(x.date)+'</td><td>'+esc(x.customerName)+'</td><td>'+fmt(sub)+'</td><td>'+fmt(x.taxAmount)+'</td><td>'+fmt(x.total)+'</td><td>'+fmt(paidFor(x))+'</td><td>'+fmt(invoiceDue(x))+'</td></tr>';}).join("")||'<tr><td colspan="8">No invoices in selected period.</td></tr>';
    byId("reportExpenseRows").innerHTML=expenses.map(function(x){return '<tr><td>'+esc(x.date)+'</td><td>'+esc(x.category)+'</td><td>'+esc(x.description)+'</td><td>'+fmt(x.amount)+'</td></tr>';}).join("")||'<tr><td colspan="4">No expenses in selected period.</td></tr>';
  }
  function addInvoiceGST(){
    if(typeof window.saveInvoice==="function"){
      var originalSave=window.saveInvoice;
      window.saveInvoice=function(){
        var beforeCount=db.invoices.length;
        originalSave();
        if(db.invoices.length<=beforeCount)return;
        var inv=db.invoices[db.invoices.length-1];
        if(!inv)return;
        var subtotal=inv.items.reduce(function(a,x){return a+num(x.amount);},0);
        var enabled=byId("gstEnabled").checked,rate=enabled?num(byId("gstRate").value):0;
        var tax=Math.round((subtotal*rate/100+Number.EPSILON)*100)/100;
        inv.subtotal=Math.round(subtotal*100)/100;inv.taxRate=rate;inv.taxType=byId("gstType").value;inv.taxAmount=tax;inv.total=Math.round((subtotal+tax+Number.EPSILON)*100)/100;
        persist();
        if(typeof window.viewInvoice==="function")window.viewInvoice(inv.id);
      };
    }
    if(typeof window.viewInvoice==="function"){
      var originalView=window.viewInvoice;
      window.viewInvoice=function(id){
        originalView(id);
        var inv=db.invoices.find(function(x){return x.id===id;});if(!inv)return;
        var total=byId("printTotal");if(!total)return;
        var sub=inv.subtotal!=null?inv.subtotal:inv.total,tax=num(inv.taxAmount),paid=paidFor(inv),due=invoiceDue(inv);
        total.innerHTML="Subtotal: "+fmt(sub)+"<br>"+(tax>0?((inv.taxType==="inter"?"IGST ("+num(inv.taxRate)+"%): "+fmt(tax):"CGST ("+(num(inv.taxRate)/2)+"%): "+fmt(tax/2)+"<br>SGST ("+(num(inv.taxRate)/2)+"%): "+fmt(tax/2))+"<br>"):"")+
          "Grand Total: "+fmt(inv.total)+"<br>Paid: "+fmt(paid)+"<br>Balance Due: "+fmt(due);
      };
    }
  }
  function addInvoiceCancel(){
    var oldRender=window.renderAll;
    if(typeof oldRender==="function"){
      window.renderAll=function(){oldRender();var rows=byId("historyRows");if(!rows)return;db.invoices.slice().reverse().forEach(function(inv){var tr=Array.from(rows.querySelectorAll("tr")).find(function(r){return r.firstElementChild&&r.firstElementChild.textContent===inv.no;});if(!tr)return;var action=tr.lastElementChild;if(action&&!action.querySelector("[data-cancel-invoice]")){var b=document.createElement("button");b.className="secondary";b.textContent="Cancel";b.dataset.cancelInvoice=inv.id;b.disabled=inv.status==="Cancelled";b.addEventListener("click",function(){if(confirm("Mark invoice "+inv.no+" as cancelled? It will remain in records but be excluded from reports.")){inv.status="Cancelled";persist();renderFeatureTables();window.renderAll();}});action.appendChild(b);}if(inv.status==="Cancelled")tr.style.opacity=".55";});filterHistory();};
    }
  }
  function installAutoBackup(){
    var backupCard=byId("backup");
    if(backupCard&&!byId("recoverAutoBackup")){
      var b=document.createElement("button");b.id="recoverAutoBackup";b.className="secondary";b.type="button";b.textContent="Recover Last Automatic Backup";
      var p=document.createElement("p");p.className="muted";p.textContent="The app keeps a recent safety copy in this browser when records are saved. It is not a substitute for downloading a backup file.";
      backupCard.querySelector(".card").appendChild(p);backupCard.querySelector(".card").appendChild(b);
      b.addEventListener("click",function(){
        var raw=localStorage.getItem("sse_pc_auto_backup");if(!raw){alert("No automatic backup is available in this browser.");return;}
        if(!confirm("Recover the last automatic backup? Current browser data will be replaced."))return;
        try{var d=JSON.parse(raw);if(!d||!Array.isArray(d.clients)||!Array.isArray(d.invoices)||!Array.isArray(d.rates))throw new Error("Automatic backup is invalid.");db={clients:d.clients,rates:d.rates,invoices:d.invoices,jobs:d.jobs||[],payments:d.payments||[],expenses:d.expenses||[]};persist();renderFeatureTables();window.renderAll();alert("Automatic backup recovered.");}catch(e){alert("Recovery failed: "+e.message);}
      });
    }
    if(typeof window.save==="function"&&!window.__sseAutoBackupWrapped){
      var oldSave=window.save;
      window.save=function(){oldSave();try{localStorage.setItem("sse_pc_auto_backup",JSON.stringify(db));}catch(e){}};
      window.__sseAutoBackupWrapped=true;
    }
  }
  function wrapBackup(){
    window.exportBackup=function(){
      var payload={app:"SSE BILLING",version:3,exported:new Date().toISOString(),data:db,specialRates:(function(){try{return JSON.parse(localStorage.getItem("sse_pc_special_rates_v1")||"{}");}catch(e){return {};}})()};
      var blob=new Blob([JSON.stringify(payload,null,2)],{type:"application/json"}),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="SSE-BILLING-Backup-"+today()+".json";document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(url);},1200);
    };
    window.importBackup=function(event){
      var f=event&&event.target&&event.target.files&&event.target.files[0];if(!f)return;
      var reader=new FileReader();reader.onload=function(){try{var parsed=JSON.parse(reader.result),d=parsed&&parsed.data;if(!d||!Array.isArray(d.clients)||!Array.isArray(d.rates)||!Array.isArray(d.invoices))throw new Error("Backup is missing required customer, rate or invoice lists.");if(!confirm("Restore will replace all current customers, rates, invoices, jobs, payments and expenses. Continue?"))return;db={clients:d.clients,rates:d.rates,invoices:d.invoices,jobs:Array.isArray(d.jobs)?d.jobs:[],payments:Array.isArray(d.payments)?d.payments:[],expenses:Array.isArray(d.expenses)?d.expenses:[]};try{localStorage.setItem("sse_pc_special_rates_v1",JSON.stringify(parsed.specialRates||{}));}catch(e){}persist();renderFeatureTables();if(typeof window.renderAll==="function")window.renderAll();alert("Backup restored.");}catch(e){alert("Restore failed: "+e.message);}finally{event.target.value="";}};reader.onerror=function(){alert("Could not read backup file.");};reader.readAsText(f);
    };
  }
  function init(){
    setupUI();addInvoiceGST();addInvoiceCancel();wrapBackup();installAutoBackup();
    var oldRender=window.renderAll;if(typeof oldRender==="function"){window.renderAll=function(){oldRender();renderFeatureTables();};}
    window.editJobFeature=editJob;window.deleteExpenseFeature=deleteExpense;
    if(byId("invDate"))byId("invDate").value=today();
    renderReports();
  }
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();