'use strict';
const el=id=>document.getElementById(id);
let subjects=[], tasks=[], filter='all';
async function request(path, options={}){
  const response=await fetch(path,{headers:{'Content-Type':'application/json'},...options});
  const result=await response.json();
  if(!response.ok) throw new Error(result.error || 'Request failed');
  return result;
}
function message(text,error=false){const target=el('notice');target.textContent=text;target.classList.toggle('error',error);}
function element(tag,className,text){const e=document.createElement(tag);if(className)e.className=className;if(text!==undefined)e.textContent=text;return e;}
function render(){
  el('count-subjects').textContent=subjects.length;
  el('count-pending').textContent=tasks.filter(t=>t.status==='pending').length;
  el('count-completed').textContent=tasks.filter(t=>t.status==='completed').length;
  const list=el('subjects');list.replaceChildren();
  for(const subject of subjects) list.append(element('li','',subject.name));
  if(!subjects.length) list.append(element('li','empty','No subjects added yet.'));
  const select=el('task-subject'), selected=select.value;select.replaceChildren(new Option('Select a subject',''));
  for(const s of subjects) select.add(new Option(s.name,String(s.id)));
  if(subjects.some(s=>String(s.id)===selected))select.value=selected;
  const today=new Date().toLocaleDateString('en-CA');
  const filtered=tasks.filter(t=>filter==='all'||(filter==='upcoming'?(t.status==='pending'&&t.due_date>=today):t.status===filter));
  const container=el('task-list');container.replaceChildren();
  if(!filtered.length){container.append(element('p','empty','No tasks for this view.'));return;}
  for(const t of filtered){
    const row=element('article','task '+t.status),main=element('div','task-main'),badge=element('span','task-kind '+t.kind,t.kind),copy=element('div');
    copy.append(element('h3','',t.title),element('p','',`${t.subject_name} · Due ${t.due_date}`));main.append(badge,copy);
    const button=element('button','task-status',t.status==='pending'?'Mark completed':'Mark pending');
    button.type='button';button.addEventListener('click',()=>setStatus(t));row.append(main,button);container.append(row);
  }
}
async function reload(){[subjects,tasks]=await Promise.all([request('/api/subjects'),request('/api/tasks')]);render();}
async function setStatus(task){try{await request(`/api/tasks/${task.id}/status`,{method:'PATCH',body:JSON.stringify({status:task.status==='pending'?'completed':'pending'})});message('Task status updated.');await reload();}catch(e){message(e.message,true);}}
el('subject-form').addEventListener('submit',async event=>{event.preventDefault();const form=event.currentTarget;try{await request('/api/subjects',{method:'POST',body:JSON.stringify({name:el('subject-name').value})});form.reset();message('Subject added.');await reload();}catch(e){message(e.message,true);}});
el('task-form').addEventListener('submit',async event=>{event.preventDefault();const f=event.currentTarget;try{await request('/api/tasks',{method:'POST',body:JSON.stringify({title:el('task-title').value,subject_id:el('task-subject').value,kind:el('task-kind').value,due_date:el('task-date').value})});f.reset();message('Task added.');await reload();}catch(e){message(e.message,true);}});
for(const button of document.querySelectorAll('.filter')) button.addEventListener('click',()=>{filter=button.dataset.filter;for(const btn of document.querySelectorAll('.filter'))btn.classList.toggle('active',btn===button);render();});
reload().catch(e=>message(e.message,true));
