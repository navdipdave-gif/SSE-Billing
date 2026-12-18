/* SSE BILLING PC: payment status, customer balance and invoice bank details */
(function(){
"use strict";
function el(id){return document.getElementById(id);}
function money(n){return "₹"+(Number(n)||0).toFixed(2);}
function esc(s){return String(s==null?"":s).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];});}
function paid(inv){return (db.payments||[]).filter(function(p){return p.invoiceId===inv.id;}).reduce(function(a,p){return a+(Number(p.amount)||0);},0);}
function due(inv){return Math.max(0,(Number(inv.total)||0)-paid(inv));}
function status(inv){return due(inv)<=0.005?"Paid":paid(inv)>0?"Partially Paid":"Pending";}
function saveLocal(){if(typeof save==="function")save();}
function bank(){if(!db.settings||typeof db.settings!=="object")db.settings={};if(!db.settings.bankDetails)db.settings.bankDetails={};return db.settings.bankDetails;}
function init(){
 var nav=document.querySelector("nav"),main=document.querySelector("main");if(!nav||!main)return;
 if(!document.querySelector('[data-tab="settings"]')){
  var b=document.createElement("button");b.type="button";b.dataset.tab="settings";b.textContent="Settings";b.addEventListener("click",function(){document.querySelectorAll("nav button").forEach(function(x){x.classList.toggle("active",x===b);});document.querySelectorAll(".panel").forEach(function(x){x.classList.toggle("active",x.id==="settings");});});nav.appendChild(b);
 }
 if(!el("settings")){
  var sec=document.createElement("section");sec.id="settings";sec.className="panel";
  sec.innerHTML='<h2>Settings</h2><div class="card"><h3>Invoice Payment Details</h3><p class="muted">Saved locally on this PC. Only filled fields appear on invoices.</p><div class="grid"><label>Bank Name<input id="sseBankName"></label><label>Account Holder Name<input id="sseBankHolder"></label><label>Account Number<input id="sseBankAccount"></label><label>IFSC Code<input id="sseBankIfsc"></label><label>Branch Name<input id="sseBankBranch"></label><label>UPI ID (optional)<input id="sseBankUpi"></label></div><label>QR Image (optional, PNG/JPG/WebP, max 500 KB)<input id="sseBankQr" type="file" accept="image/png,image/jpeg,image/webp"></label><div id="sseBankQrPreview"></div><button class="primary" id="sseSaveBank">Save Bank Details</button><button class="secondary" id="sseRemoveQr">Remove QR</button><p id="sseBankMsg" class="muted"></p></div>';
  main.appendChild(sec);
 }
 var d=bank();
 [["sseBankName","bankName"],["sseBankHolder","accountHolder"],["sseBankAccount","accountNumber"],["sseBankIfsc","ifsc"],["sseBankBranch","branch"],["sseBankUpi","upiId"]].forEach(function(x){el(x[0]).value=d[x[1]]||"";});
 function preview(){el("sseBankQrPreview").innerHTML=d.qrData?'<img alt="Payment QR" style="max-width:150px;max-height:150px" src="'+d.qrData+'">':"";}
 preview();
 el("sseSaveBank").onclick=function(){d.bankName=el("sseBankName").value.trim();d.accountHolder=el("sseBankHolder").value.trim();d.accountNumber=el("sseBankAccount").value.trim();d.ifsc=el("sseBankIfsc").value.trim().toUpperCase();d.branch=el("sseBankBranch").value.trim();d.upiId=el("sseBankUpi").value.trim();saveLocal();el("sseBankMsg").textContent="Bank details saved on this PC.";};
 el("sseBankQr").onchange=function(){var f=this.files&&this.files[0];if(!f)return;if(f.size>512000){alert("Please choose an image smaller than 500 KB.");this.value="";return;}var r=new FileReader();r.onload=function(){d.qrData=String(r.result);saveLocal();preview();el("sseBankMsg").textContent="QR image saved locally.";};r.readAsDataURL(f);};
 el("sseRemoveQr").onclick=function(){delete d.qrData;saveLocal();preview();el("sseBankQr").value="";};
 // Add customer balances to Reports.
 var report=el("reports");if(report&&!el("sseCustomerBalance")){
  var card=document.createElement("div");card.className="card";card.id="sseCustomerBalance";card.innerHTML='<h3>Customer-wise Balance</h3><div class="tablewrap"><table><thead><tr><th>Customer</th><th>Total Invoice</th><th>Received</th><th>Outstanding</th></tr></thead><tbody id="sseCustomerBalanceRows"></tbody></table></div>';report.appendChild(card);
 }
 function renderBalances(){
  if(!el("sseCustomerBalanceRows"))return;
  var sums={};(db.invoices||[]).filter(function(i){return i.status!=="Cancelled";}).forEach(function(i){var k=i.customerId||i.customerName||"unknown";if(!sums[k])sums[k]={name:i.customerName||"Unknown",total:0,paid:0,due:0};sums[k].total+=Number(i.total)||0;sums[k].paid+=paid(i);sums[k].due+=due(i);});
  el("sseCustomerBalanceRows").innerHTML=Object.keys(sums).map(function(k){var x=sums[k];return "<tr><td>"+esc(x.name)+"</td><td>"+money(x.total)+"</td><td>"+money(x.paid)+"</td><td>"+money(x.due)+"</td></tr>";}).join("")||'<tr><td colspan="4">No customer balances.</td></tr>';
 }
 // Add explicit status to invoice history rows.
 function decorateHistory(){
  var rows=el("historyRows");if(!rows)return;
  var table=rows.closest("table"),head=table&&table.querySelector("thead tr");
  if(head&&!head.querySelector('[data-sse-status-head]')){var th=document.createElement("th");th.dataset.sseStatusHead="1";th.textContent="Payment Status";head.insertBefore(th,head.lastElementChild);}
  (db.invoices||[]).slice().reverse().forEach(function(inv){var tr=Array.from(rows.querySelectorAll("tr")).find(function(r){return r.firstElementChild&&r.firstElementChild.textContent===inv.no;});if(!tr)return;var cell=tr.querySelector("[data-sse-status]");if(!cell){cell=document.createElement("td");cell.dataset.sseStatus="1";var action=tr.lastElementChild;tr.insertBefore(cell,action);}cell.textContent=inv.status==="Cancelled"?"Cancelled":status(inv);});
 }
 var oldRender=window.renderAll;if(typeof oldRender==="function"&&!window.__sseStatusRenderWrapped){window.renderAll=function(){oldRender();decorateHistory();renderBalances();};window.__sseStatusRenderWrapped=true;}
 var oldView=window.viewInvoice;if(typeof oldView==="function"&&!window.__sseBankInvoiceWrapped){window.viewInvoice=function(id){oldView(id);var inv=(db.invoices||[]).find(function(x){return x.id===id;});if(!inv)return;var total=el("printTotal");if(!total)return;var parts=[];if(d.bankName)parts.push("Bank: "+esc(d.bankName));if(d.accountHolder)parts.push("Account Holder: "+esc(d.accountHolder));if(d.accountNumber)parts.push("Account Number: "+esc(d.accountNumber));if(d.ifsc)parts.push("IFSC: "+esc(d.ifsc));if(d.branch)parts.push("Branch: "+esc(d.branch));if(d.upiId)parts.push("UPI ID: "+esc(d.upiId));total.innerHTML=esc(total.textContent)+"<br>Payment Status: "+status(inv)+(parts.length?"<br><br><b>Payment Details</b><br>"+parts.join("<br>"):"")+(d.qrData?'<br><img alt="Payment QR" style="max-width:130px;max-height:130px" src="'+d.qrData+'">':"");};window.__sseBankInvoiceWrapped=true;}
 renderBalances();decorateHistory();
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();