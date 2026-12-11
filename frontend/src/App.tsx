import { useEffect, useRef, useState } from 'react';
import { Button, Textarea, Spinner } from '@fluentui/react-components';
import { getHealth, processEmail, recordDecision, percent, type Case, type Decision } from './api';
import { Icon, SignalArt } from './Icons';

const storageKey = 'relay.cases.v1';
function restore(): Case[] {
  try { const value: unknown = JSON.parse(sessionStorage.getItem(storageKey) || '[]'); return Array.isArray(value) ? value.filter(row => row && typeof row.id === 'string' && typeof row.email === 'string') : []; } catch { return []; }
}
const labels = { approved: 'Approved', escalated: 'Escalated', pending: 'Needs review' };
import examples from './examples.json';
const titleOf = (c: Case) => c.email.trim().split('\n')[0]!.replace(/^subject:\s*/i, '') || c.category;
function Badge({decision}: {decision?: Decision}) { return <span className={`badge ${decision || 'pending'}`}>{labels[decision || 'pending']}</span>; }
function TriageFacts({item}: {item: Case}) {
  return <dl className="facts">{[['Category',item.category],['Priority',item.priority],['Sentiment',item.sentiment],['Triage confidence',percent(item.triageConfidence)]].map(([k,v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>;
}
function Detail({item, onDecide, busy}: {item: Case; onDecide: (d: Decision) => void; busy: boolean}) {
  const article = typeof item.article === 'string' ? item.article : [item.article?.title, item.article?.content || item.article?.body].filter(Boolean).join('\n');
  return <section className="card detail" aria-label="Selected case"><div className="split"><span className="eyebrow">Case detail</span><Badge decision={item.decision}/></div><h2>{titleOf(item)}</h2><small className="case-id">Case {item.id} · {item.mode} mode</small>
    <TriageFacts item={item}/>
    <details><summary>Original email</summary><p className="verbatim">{item.email}</p></details>
    <div className="section-title"><Icon name="book"/><h3>Knowledge article</h3></div><p className="verbatim">{article || (item.knowledgeArticleId ? 'Matched article' : 'No article matched.')}</p>{item.knowledgeArticleId && <small>Reference: {item.knowledgeArticleId}</small>}
    <div className="recommendation"><div className="section-title"><Icon name="route"/><h3>Suggested resolution</h3></div><p className="verbatim">{item.resolution}</p><small>Resolution confidence: <strong>{percent(item.confidence)}</strong></small></div>
    {item.decision ? <p role="status">Decision recorded: <strong>{labels[item.decision]}</strong>.</p> : <div className="actions"><Button appearance="primary" icon={<Icon name="check"/>} disabled={busy} onClick={() => onDecide('approved')}>Approve resolution</Button><Button icon={<Icon name="flag"/>} disabled={busy} onClick={() => onDecide('escalated')}>Escalate case</Button>{busy && <Spinner size="tiny" label="Saving decision"/>}</div>}
  </section>;
}
export default function App() {
  const [cases,setCases] = useState<Case[]>(restore);
  const [screen,setScreen] = useState<'intake'|'review'>(location.hash === '#review' ? 'review' : 'intake');
  const [selected,setSelected] = useState(cases[0]?.id || '');
  const [scenario,setScenario] = useState(0);
  const example = examples[scenario];
  const [email,setEmail] = useState('');
  const [processing,setProcessing] = useState(false);
  const [saving,setSaving] = useState('');
  const [formError,setFormError] = useState('');
  const [decisionError,setDecisionError] = useState<{id: string; message: string} | null>(null);
  const [query,setQuery] = useState('');
  const [filter,setFilter] = useState('all');
  const [health,setHealth] = useState('Connecting');
  const [healthKey,setHealthKey] = useState(0);
  const focusHeading = useRef(false);
  const heading = useRef<HTMLHeadingElement>(null);
  const input = useRef<HTMLTextAreaElement>(null);
  useEffect(() => { try { sessionStorage.setItem(storageKey, JSON.stringify(cases)); } catch { /* Memory remains available if browser storage is full. */ } }, [cases]);
  useEffect(() => { let active = true; getHealth().then(h => { if(active) setHealth(['ok','healthy','online','ready','up'].includes(h.status.toLowerCase()) ? `${h.mode === 'foundry' ? 'Foundry' : 'Offline'} mode` : `Service: ${h.status}`); }).catch(() => { if(active) setHealth('Unavailable'); }); return () => {active=false;}; }, [healthKey]);
  useEffect(() => { const sync = () => {focusHeading.current=true; setScreen(location.hash === '#review' ? 'review' : 'intake');}; window.addEventListener('hashchange',sync); return () => window.removeEventListener('hashchange',sync); }, []);
  useEffect(() => { if(focusHeading.current) { heading.current?.focus(); focusHeading.current=false; } },[screen]);
  const navigate = (next: 'intake'|'review') => { focusHeading.current=true; location.hash=next; setScreen(next); };
  const pending = cases.filter(c => !c.decision).length;
  const visible = cases.filter(c => (filter === 'all' || (c.decision || 'pending') === filter) && `${c.email} ${c.category} ${c.id}`.toLowerCase().includes(query.trim().toLowerCase()));
  const item = visible.find(c => c.id === selected) || visible[0];
  async function process() {
    if (!email.trim()) { setFormError('Enter an email before starting triage.'); input.current?.focus(); return; }
    setProcessing(true); setFormError('');
    try { const result = await processEmail(email.trim()); const c: Case = {...result, email:email.trim(), created:Date.now()}; setCases(prev => [c,...prev.filter(p => p.id !== c.id)]); setSelected(c.id); setEmail(''); setFilter('all'); setQuery(''); }
    catch(e) { setFormError(e instanceof Error ? e.message : 'Processing failed. Please try again.'); } finally { setProcessing(false); }
  }
  async function decide(decision: Decision) {
    if (!item || saving) return;
    const id = item.id; setSaving(id); setDecisionError(null);
    try { const result = await recordDecision(id,decision); if(!['approved','escalated'].includes(result.decision)) throw new Error('The service did not confirm the decision.'); setCases(prev => prev.map(c => c.id === id ? {...c, decision:result.decision} : c)); }
    catch(e) { setDecisionError({id,message:e instanceof Error ? e.message : 'Decision could not be saved.'}); } finally { setSaving(''); }
  }
  return <div className="app"><a href="#main" className="skip" onClick={e => {e.preventDefault(); heading.current?.focus();}}>Skip to workspace</a><header><div className="top wrap"><div className="brand"><span className="mark" aria-hidden="true">≋</span><span>IT Service Desk Email Automation Copilot</span></div><div className="health" role="status"><Icon name="pulse" size={16}/>{health}{health === 'Unavailable' && <button onClick={() => {setHealth('Connecting');setHealthKey(v=>v+1);}}>Retry</button>}</div></div></header>
  <nav aria-label="Workspace" className="nav"><div className="wrap tabs">{(['intake','review'] as const).map(s => <a key={s} href={`#${s}`} aria-current={screen === s ? 'page' : undefined} onClick={e => {e.preventDefault();navigate(s);}}><Icon name={s === 'intake' ? 'mail' : 'stack'} size={18}/>{s === 'intake' ? 'Service Desk Dashboard' : 'Resolution Dashboard'}</a>)}</div></nav>
  <main id="main" className="wrap"><div className="hero"><div><span className="eyebrow hero-label">Support workspace / {screen === 'intake' ? '01' : '02'}</span><h1 ref={heading} tabIndex={-1}>{screen === 'intake' ? 'Service Desk Dashboard' : 'Resolution Dashboard'}</h1><p>{screen === 'intake' ? 'Turn incoming support emails into cases ready for review.' : 'Review the evidence and decide how each case moves forward.'}</p></div><SignalArt/></div>
  {screen === 'intake' ? <div className="grid intake"><section className="card"><div className="section-title"><span className="tile"><Icon name="mail"/></span><h2>Process an email</h2></div><p className="muted">Paste the customer’s message to classify the issue and draft a resolution.</p><form onSubmit={e=>{e.preventDefault();void process();}}><label htmlFor="test-scenario">Test scenario</label><select id="test-scenario" value={scenario} disabled={processing} onChange={e=>setScenario(Number(e.target.value))}>{examples.map((s,i)=><option key={s.articleId} value={i}>{s.subject}</option>)}</select><p className="muted" aria-live="polite">Expected: {example.category} · Article #{example.articleId}: {example.article}</p><div className="split field-head"><label htmlFor="email">Customer email</label><button type="button" className="link" disabled={processing || !!email.trim()} onClick={()=>{setEmail(`Subject: ${example.subject}\n\n${example.body}`);setFormError('');input.current?.focus();}}>Use example</button></div><Textarea id="email" maxLength={12000} ref={input} className="email" disabled={processing} aria-describedby={formError ? 'form-error' : 'input-hint'} value={email} placeholder="Paste the subject and message here…" resize="vertical" onChange={(_,data)=>{setEmail(data.value);setFormError('');}}/><small id="input-hint">Include the subject line if available.</small>{formError && <p id="form-error" className="error" role="alert">{formError}</p>}<div className="submit"><Button type="submit" appearance="primary" disabled={processing} icon={processing ? <Spinner size="tiny"/> : <Icon name="arrow"/>} iconPosition="after">{processing ? 'Analyzing…' : 'Analyze email'}</Button></div></form></section>
    <aside className="card overview"><span className="eyebrow">This tab</span><h2>Queue overview</h2><div className="metrics"><div><b>{cases.length}</b><span>Total cases</span></div><div><b>{pending}</b><span>Need review</span></div></div><section aria-label="Last triage" aria-live="polite"><h3>Last triage</h3>{cases[0] ? <><strong>{titleOf(cases[0])}</strong><TriageFacts item={cases[0]}/></> : <p>No email analyzed yet.</p>}</section><h3>Review workflow</h3><ol className="steps"><li><strong>Classify</strong><small>Identify intent, sentiment and urgency.</small></li><li><strong>Match</strong><small>Find a relevant knowledge article.</small></li><li><strong>Decide</strong><small>Approve a resolution or escalate.</small></li></ol><button className="link next" onClick={()=>{setSelected(cases[0]?.id || '');setFilter('all');setQuery('');navigate('review');}}>Open Resolution Dashboard <Icon name="arrow" size={16}/></button></aside></div> : <div className="grid review"><aside className="card queue"><div className="split"><h2>Case queue</h2><span className="count">{cases.length}</span></div><label htmlFor="search">Search cases</label><input id="search" type="search" placeholder="Subject, category or ID" value={query} onChange={e=>setQuery(e.target.value)}/><label htmlFor="status">Decision status</label><select id="status" value={filter} onChange={e=>setFilter(e.target.value)}><option value="all">All decisions</option>{Object.entries(labels).map(([v,l])=><option key={v} value={v}>{l}</option>)}</select><ul className="case-list">{visible.map(c=><li key={c.id}><button aria-current={item?.id === c.id ? 'true' : undefined} onClick={()=>setSelected(c.id)}><strong>{titleOf(c)}</strong><small>{c.category} · {c.priority}</small><Badge decision={c.decision}/></button></li>)}</ul>{!visible.length && <small>{cases.length ? 'No matching cases.' : 'Your queue is empty.'}</small>}</aside>
    <div>{item ? <><Detail item={item} onDecide={decide} busy={!!saving}/>{decisionError?.id === item.id && <p role="alert" className="error">{decisionError.message}</p>}</> : <section className="card empty"><span className="tile"><Icon name="stack" size={25}/></span><h2>{cases.length ? 'No matching results' : 'No cases to review yet'}</h2><p>{cases.length ? 'Try another search or clear the decision filter.' : 'Process a customer email to see its triage and suggested resolution here.'}</p><Button appearance="primary" onClick={()=>{if(cases.length){setQuery('');setFilter('all');}else navigate('intake');}}>{cases.length ? 'Clear filters' : 'Go to email intake'}</Button></section>}</div></div>}
  </main><footer className="wrap">Support operations workspace</footer></div>;
}
