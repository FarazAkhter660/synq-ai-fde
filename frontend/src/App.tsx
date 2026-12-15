import { useMemo, useState } from "react";
import { Activity, ArrowDownLeft, ArrowUpRight, Bell, BookOpen, Building2, Check, ChevronDown, CircleHelp, Command, Database, FileCheck2, FileClock, FileText, Filter, KeyRound, LockKeyhole, Search, Send, ShieldCheck, Sparkles, TrendingUp, UploadCloud, Users, X, AlertTriangle, PanelTop, Eye, EyeOff } from "lucide-react";

type Role = "operations" | "finance";
type Answer = {status:string;net_days?:number;citations:{document_id:string;revision:number;line:string}[]};
const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
const sample = [
  {supplier:"Kite Bearings",document:"terms-01",revision:3,visibility:"Finance",status:"Current",terms:"Net 45 days",updated:"Today"},
  {supplier:"Kite Bearings",document:"terms-02",revision:1,visibility:"Operations",status:"Current",terms:"Net 30 days",updated:"Today"},
  {supplier:"Finch Metals",document:"terms-03",revision:4,visibility:"Operations",status:"Withdrawn",terms:"—",updated:"Today"},
  {supplier:"Cedar Components",document:"terms-04",revision:1,visibility:"Operations",status:"Needs review",terms:"Not stated",updated:"Today"},
  {supplier:"Wren Plastics",document:"terms-05",revision:2,visibility:"Finance",status:"Finance only",terms:"Net 75 days",updated:"Today"}
];
const initials=(s:string)=>s.split(" ").map(x=>x[0]).slice(0,2).join("").toUpperCase();
export default function App(){
  const [role,setRole]=useState<Role>("operations");
  const [token,setToken]=useState("");
  const [showToken,setShowToken]=useState(false);
  const [supplier,setSupplier]=useState("Kite Bearings");
  const [question,setQuestion]=useState("What are the payment terms?");
  const [answer,setAnswer]=useState<Answer|null>(null);
  const [loading,setLoading]=useState(false);
  const [error,setError]=useState("");
  const [query,setQuery]=useState("");
  const [filter,setFilter]=useState("All documents");
  const [apiUrl,setApiUrl]=useState(API);
  const [apiOpen,setApiOpen]=useState(false);
  const [tab,setTab]=useState("Overview");
  const [feedFile,setFeedFile]=useState<File|null>(null);
  const visible=useMemo(()=>sample.filter(d=>(role==="finance"||d.visibility==="Operations"||d.status==="Withdrawn")&&(filter==="All documents"||d.status===filter)&&[d.supplier,d.document,d.terms].join(" ").toLowerCase().includes(query.toLowerCase())),[role,filter,query]);
  async function ask(){
    setLoading(true);setError("");setAnswer(null);
    try{
      if(!token.trim()) throw new Error("Enter a reader bearer token in Settings to connect to the API.");
      const response=await fetch(apiUrl.replace(/\/$/,"")+"/answers",{method:"POST",headers:{"Content-Type":"application/json","Authorization":`Bearer ${token.trim()}`},body:JSON.stringify({supplier,question})});
      const data=await response.json();
      if(!response.ok) throw new Error(data.detail||`Request failed (${response.status})`);
      setAnswer(data);
    }catch(e){setError(e instanceof Error?e.message:"Unable to reach the API.");}
    finally{setLoading(false);}
  }
  function exportEvidence(){
    const rows=[["Supplier","Document","Revision","Visibility","Status","Payment terms"],...visible.map(d=>[d.supplier,d.document,d.revision,d.visibility,d.status,d.terms])];
    const csv=rows.map(r=>r.map(v=>`"${String(v).replace(/"/g,'""')}"`).join(",")).join("\n");
    const url=URL.createObjectURL(new Blob([csv],{type:"text/csv"}));const a=document.createElement("a");a.href=url;a.download="synq-evidence-inventory.csv";a.click();URL.revokeObjectURL(url);
  }
  return <div className="shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-mark"><Command size={20}/></div><span>synq<span className="brand-dot">.</span></span><span className="workspace-tag">PILOT</span></div>
      <div className="workspace"><div className="workspace-icon"><Building2 size={16}/></div><div><strong>Alder Manufacturing</strong><small>Procurement workspace</small></div><ChevronDown size={15}/></div>
      <div className="nav-caption">WORKSPACE</div>
      {["Overview","Documents","Ask Synq","Activity"].map((x,i)=><button key={x} className={tab===x?"nav-item active":"nav-item"} onClick={()=>setTab(x)}>{[<PanelTop size={17}/>,<FileText size={17}/>,<Sparkles size={17}/>,<Activity size={17}/>][i]}{x}{x==="Documents"&&<span className="nav-count">12</span>}</button>)}
      <div className="nav-caption second">MANAGE</div>
      <button className="nav-item" onClick={()=>setApiOpen(true)}><KeyRound size={17}/>API & credentials</button>
      <button className="nav-item" onClick={()=>setApiOpen(true)}><Users size={17}/>Team & access</button>
      <div className="sidebar-bottom"><div className="help-card"><div className="help-icon"><CircleHelp size={17}/></div><strong>Need a hand?</strong><p>Learn how Synq verifies supplier evidence.</p><a href="https://github.com/FarazAkhter660/synq-ai-fde" target="_blank" rel="noreferrer">View implementation <ArrowUpRight size={13}/></a></div><div className="profile"><div className="avatar">FA</div><div><strong>Workspace admin</strong><small>admin@alder.example</small></div><ChevronDown size={15}/></div></div>
    </aside>
    <main className="main">
      <header className="topbar"><div className="breadcrumbs">Workspace <span>/</span> {tab}</div><div className="top-actions"><span className="secure"><span/> All systems operational</span><button className="icon-btn" aria-label="Notifications"><Bell size={18}/><i/></button><div className="top-avatar">FA</div></div></header>
      <div className="page">
        <div className="page-heading"><div><div className="eyebrow"><span className="eyebrow-dot"/> PROCUREMENT INTELLIGENCE</div><h1>{tab==="Ask Synq"?"Ask with evidence":tab==="Documents"?"Document intelligence":tab==="Activity"?"Event activity":"Good morning, team"}<span className="heading-period">.</span></h1><p className="subtitle">A clear view of supplier commitments, backed by the exact source.</p></div><div className="heading-actions"><button className="btn secondary" onClick={()=>setApiOpen(true)}><KeyRound size={15}/> Connect API</button><button className="btn primary" onClick={()=>document.getElementById("file-input")?.click()}><UploadCloud size={16}/> Upload feed</button><input id="file-input" hidden type="file" accept=".jsonl,.json" onChange={e=>setFeedFile(e.target.files?.[0]||null)}/></div></div>
        {feedFile&&<div className="file-notice"><FileCheck2 size={16}/>{feedFile.name} selected. Feed replay is run securely through the backend CLI; this dashboard does not upload it yet.<button onClick={()=>setFeedFile(null)}><X size={15}/></button></div>}
        <section className="stats">
          <div className="stat-card"><div className="stat-top"><span>Total documents</span><span className="stat-icon blue"><FileText size={17}/></span></div><div className="stat-value">12</div><div className="stat-foot"><span className="trend"><TrendingUp size={13}/> 2 new</span> in latest feed</div></div>
          <div className="stat-card"><div className="stat-top"><span>Verified terms</span><span className="stat-icon green"><ShieldCheck size={17}/></span></div><div className="stat-value">8</div><div className="stat-foot"><span className="trend">Evidence-backed</span> answers available</div></div>
          <div className="stat-card"><div className="stat-top"><span>Needs attention</span><span className="stat-icon amber"><AlertTriangle size={17}/></span></div><div className="stat-value">2</div><div className="stat-foot"><span className="muted">1 missing · 1 withdrawn</span></div></div>
          <div className="stat-card"><div className="stat-top"><span>Feed health</span><span className="stat-icon violet"><Database size={17}/></span></div><div className="stat-value status-value"><span className="status-dot"/> Healthy</div><div className="stat-foot">PostgreSQL connection status</div></div>
        </section>
        <section className="ask-panel"><div className="ask-intro"><div className="ask-icon"><Sparkles size={18}/></div><div><h2>Ask Synq</h2><p>Get an answer grounded in the latest visible supplier documents.</p></div><span className="deterministic">DETERMINISTIC EVIDENCE</span></div><div className="ask-controls"><div className="field supplier-field"><label>SUPPLIER</label><select value={supplier} onChange={e=>{setSupplier(e.target.value);setAnswer(null)}}><option>Kite Bearings</option><option>Finch Metals</option><option>Cedar Components</option><option>Wren Plastics</option></select></div><div className="field question-field"><label>YOUR QUESTION</label><input value={question} onChange={e=>setQuestion(e.target.value)} onKeyDown={e=>{if(e.key==="Enter")ask()}}/></div><button className="ask-button" onClick={ask} disabled={loading}>{loading?"Checking…":<>Ask question <Send size={15}/></>}</button></div>
          {error&&<div className="error-box"><AlertTriangle size={16}/>{error}</div>}
          {answer&&<div className={`answer-box ${answer.status}`}><div className="answer-head"><div><span className="answer-label">RESULT</span><h3>{answer.status==="answered"?`Net ${answer.net_days} days`:answer.status==="conflicting_evidence"?"Conflicting evidence":"Insufficient evidence"}</h3></div><span className="answer-pill">{answer.status.replaceAll("_"," ")}</span></div><p>{answer.status==="answered"?"The visible current documents agree on this payment term.":answer.status==="conflicting_evidence"?"Visible current documents contain different payment terms. No value has been selected.":"No exact payment-terms line was found in the current documents visible to this role."}</p>{answer.citations?.length>0&&<div className="citations"><label>SOURCE CITATIONS</label>{answer.citations.map(c=><div className="citation" key={c.document_id}><FileCheck2 size={15}/><span><b>{c.document_id}</b> · revision {c.revision}<small>{c.line}</small></span></div>)}</div>}</div>}
          <div className="role-hint"><LockKeyhole size={13}/> Viewing as <b>{role==="finance"?"Finance":"Operations"}</b><span>·</span><button onClick={()=>setRole(role==="finance"?"operations":"finance")}>Switch role view</button><span className="role-hint-end">Role enforcement happens on the API.</span></div>
        </section>
        <section className="content-grid">
          <div className="panel docs-panel"><div className="panel-heading"><div><h2>Supplier documents</h2><p>Latest known document revisions</p></div><button className="text-btn" onClick={exportEvidence}>Export <ArrowUpRight size={14}/></button></div><div className="table-toolbar"><div className="search-box"><Search size={15}/><input placeholder="Search supplier or document…" value={query} onChange={e=>setQuery(e.target.value)}/></div><div className="filter-wrap"><Filter size={14}/><select value={filter} onChange={e=>setFilter(e.target.value)}><option>All documents</option><option>Current</option><option>Withdrawn</option><option>Needs review</option><option>Finance only</option></select></div></div><div className="table-wrap"><table><thead><tr><th>SUPPLIER / DOCUMENT</th><th>REVISION</th><th>VISIBILITY</th><th>PAYMENT TERMS</th><th>STATUS</th></tr></thead><tbody>{visible.map(d=><tr key={d.document}><td><div className="supplier-name"><span className="supplier-avatar">{initials(d.supplier)}</span><span><b>{d.supplier}</b><small>{d.document}</small></span></div></td><td><span className="revision">v{d.revision}</span></td><td><span className={d.visibility==="Finance"?"visibility finance":"visibility"}>{d.visibility}</span></td><td className="terms">{role==="operations"&&d.visibility==="Finance"?"Restricted":d.terms}</td><td><span className={`doc-status ${d.status.toLowerCase().replaceAll(" ","-")}`}><i/>{d.status}</span></td></tr>)}</tbody></table>{visible.length===0&&<div className="empty">No matching documents in this view.</div>}</div><div className="table-footer">Showing {visible.length} of {role==="finance"?12:10} documents <span>Synced moments ago</span></div></div>
          <div className="right-stack"><div className="panel activity-panel"><div className="panel-heading"><div><h2>Recent activity</h2><p>From connected supplier feeds</p></div><button className="dots" aria-label="Activity options">···</button></div><div className="timeline"><div className="timeline-item"><span className="timeline-icon green"><Check size={14}/></span><div><b>New revision indexed</b><p>Kite Bearings · terms-01</p><small>Revision 3 · just now</small></div></div><div className="timeline-item"><span className="timeline-icon amber"><FileClock size={14}/></span><div><b>Document withdrawn</b><p>Finch Metals · terms-03</p><small>Revision 4 · 2 min ago</small></div></div><div className="timeline-item"><span className="timeline-icon blue"><ArrowDownLeft size={14}/></span><div><b>Feed event received</b><p>Birch · terms-01</p><small>Revision 1 · 4 min ago</small></div></div></div><button className="panel-link" onClick={()=>setTab("Activity")}>View all activity <ArrowUpRight size={14}/></button></div>
            <div className="panel security-panel"><div className="security-mark"><ShieldCheck size={19}/></div><div><h3>Evidence over assumptions</h3><p>Synq only answers when the current, role-visible source contains an exact payment terms statement.</p><span><LockKeyhole size={12}/> Tenant isolated · Revision aware</span></div></div>
          </div>
        </section>
        <footer className="footer"><span>© 2026 Synq AI · Procurement workspace</span><span><span className="footer-green"/> Secure connection <span className="footer-sep">·</span> Powered by PostgreSQL</span></footer>
      </div>
    </main>
    {apiOpen&&<div className="modal-backdrop" onClick={()=>setApiOpen(false)}><div className="modal" onClick={e=>e.stopPropagation()}><div className="modal-head"><div><div className="modal-icon"><KeyRound size={18}/></div><h2>Connect to Synq API</h2><p>Use a reader credential generated by the backend administrator.</p></div><button className="icon-btn" onClick={()=>setApiOpen(false)}><X size={18}/></button></div><label>API BASE URL</label><input value={apiUrl} onChange={e=>setApiUrl(e.target.value)}/><label>READER BEARER TOKEN</label><div className="token-field"><input type={showToken?"text":"password"} value={token} onChange={e=>setToken(e.target.value)} placeholder="Paste operations or finance token"/><button onClick={()=>setShowToken(!showToken)}>{showToken?<EyeOff size={16}/>:<Eye size={16}/>}</button></div><div className="modal-note"><LockKeyhole size={14}/> Token remains in this browser tab and is sent only to the configured API.</div><button className="btn primary modal-save" onClick={()=>setApiOpen(false)}>Save connection</button></div></div>}
  </div>;
}
