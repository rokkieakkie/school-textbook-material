'use client';
import {useEffect,useMemo,useRef,useState} from 'react';
import {BookOpen,Printer,Search,Plus,ArrowUpRight,ArrowRight,FileText,Upload,X,Download,FolderOpen,ChevronDown,Check,LoaderCircle,Pencil,Trash2,GraduationCap,ArrowLeft,Image as ImageIcon,ZoomIn,ZoomOut,Maximize2} from 'lucide-react';
import {textbookMaterials, type Material} from './textbook-materials';
import TextbookReader from './textbook-reader';
import BookReader from './book-reader';
import {blankTestMaterials} from './lies-blank-test';
import importedDocuments from './imported-documents.json';
import pairedBlankTestAnswers from './paired-blank-test-answers.json';
import generalTestPairs from './general-test-pairs.json';
import {supplementalMaterials, supplementalTitle} from './space-supplemental-materials';
const gradeOneExamLessons=new Set(['3:2','6:1','6:2','9:1']);
const gradeTwoExamLessons=new Set(['5:1','6:1','9:2']);
const vocaMaterials:Material[]=[{id:'grade-2-unit-5-lesson-1-voca-test',title:'Voca Test',grade:2,unit:'5',lesson:'1',filename:'voca the value of lies.docx',size:19350,created_at:'2026-11-14T00:00:00+09:00',document:{href:'/materials/voca/the-value-of-lies.html',description:'The Value of Lies · Question Sheet + Answer Key · 인쇄 · Word 원본'}}];
const pairedAnswerIds=new Set([...pairedBlankTestAnswers,...generalTestPairs.flatMap(pair=>pair.answerIds)]);
const builtInMaterials=[...supplementalMaterials,...textbookMaterials,...blankTestMaterials,...vocaMaterials,...(importedDocuments as Material[]).filter(m=>!pairedAnswerIds.has(m.id))];
const isBlankTest=(m:Material)=>!!m.blankTest||(
  /\b(?:blanks?|balnk)(?=\b|\d)|뚫기/i.test(m.title)&&
  !/\b(?:summary|answers?|asnwer)(?=\b|\d)|정답|답지/i.test(m.title)&&
  !/^(?:textt?\s*-\s*blank|blank\s+how do we test$)/i.test(m.title.trim())
);
const isVocaTest=(m:Material)=>/^voca\s+test$/i.test(m.title.trim())||
  (m.grade===1&&!!m.document&&/\bvoca\b/i.test(m.title)&&!/^korean\s+voca\b/i.test(m.title.trim()));
const isTranslationMaterial=(m:Material)=>!!m.document&&/\b(?:trans(?:lation)?|trasn)\b|^\s*transwhat\b/i.test(m.title);
const trueFalseSetNumber=(m:Material)=>Number(m.title.match(/^True or False Set (\d+)$/i)?.[1]||0);
function isPastExam(material: Material) {
  if (material.document?.href.startsWith('/materials/exams/')) return true;
  const label = `${material.title} ${material.filename}`;
  return /\b(?:19|20)\d{2}\s+(?:exam|test)\b|\bpast exams?\b|기출|과거\s*시험지|(?:중간|기말|\d+\s*회)\s*고사/i.test(label);
}
function lessonMaterialPriority(m: Material) {
  if (isPastExam(m)) return 7;
  return m.book?0:isVocaTest(m)?1:isTranslationMaterial(m)?2:isBlankTest(m)?3:trueFalseSetNumber(m)?4:/^Summary Test(?:\s|$)/i.test(m.title)?5:6;
}
function pastExamDateOrder(material: Material) {
  const label = `${material.title} ${material.filename}`;
  const year = label.match(/(?:^|\D)((?:19|20)\d{2})(?!\d)/)?.[1];
  const round = label.match(/\bExam\s*(\d+)\b/i)?.[1] ?? label.match(/(\d+)\s*회/)?.[1];
  return { year: Number(year ?? Number.MAX_SAFE_INTEGER), round: Number(round ?? Number.MAX_SAFE_INTEGER) };
}
function compareLessonMaterials(a: Material, b: Material, blankNumbers: Map<string, number>) {
  const priority = lessonMaterialPriority(a) - lessonMaterialPriority(b);
  if (priority) return priority;
  if (isPastExam(a)) {
    const first = pastExamDateOrder(a);
    const second = pastExamDateOrder(b);
    return first.year - second.year || first.round - second.round;
  }
  return (blankNumbers.get(a.id) ?? 0) - (blankNumbers.get(b.id) ?? 0) || trueFalseSetNumber(a) - trueFalseSetNumber(b);
}
function lessonBlankNumbers(materials:Material[]){
  const numbers=new Map<string,number>(),used=new Set<number>(),unnumbered:Material[]=[];
  for(const m of materials.filter(isBlankTest)){
    const number=Number(m.title.match(/(?:blanks?|balnk)\s*(?:(?:test|etst)\s*)?(?:set\s*)?(\d+)/i)?.[1]);
    if(number>0&&!used.has(number)){numbers.set(m.id,number);used.add(number);}
    else unnumbered.push(m);
  }
  let next=1;
  for(const m of unnumbered){
    while(used.has(next))next++;
    numbers.set(m.id,next);used.add(next);
  }
  return numbers;
}
const officialAnswerKeyLabel = '학교 공식 답지';
const mb=(n:number)=>`${(n/1048576).toFixed(1)} MB`;
export default function Archive(){
 const [items,setItems]=useState<Material[]>(builtInMaterials),[grade,setGrade]=useState(0),[search,setSearch]=useState(''),[sort,setSort]=useState('new');
 const [loading,setLoading]=useState(true),[error,setError]=useState(''),[needsLogin,setNeedsLogin]=useState(false),[selected,setSelected]=useState<Material|null>(null);
 const [modal,setModal]=useState(false),[editing,setEditing]=useState<Material|null>(null),[title,setTitle]=useState(''),[formGrade,setFormGrade]=useState(1),[unit,setUnit]=useState(''),[lesson,setLesson]=useState(''),[file,setFile]=useState<File|null>(null);
 const [busy,setBusy]=useState(false),[formError,setFormError]=useState(''),[toast,setToast]=useState(''),[progress,setProgress]=useState(0),[deleting,setDeleting]=useState<Material|null>(null);
 const [pdfReady,setPdfReady]=useState(false);
 const [imageZoom,setImageZoom]=useState(100),[readingText,setReadingText]=useState(false),[requestedLesson,setRequestedLesson]=useState(''),[requestedUnit,setRequestedUnit]=useState('');
 const dialog=useRef<HTMLDialogElement>(null),deleteDialog=useRef<HTMLDialogElement>(null),fileInput=useRef<HTMLInputElement>(null);
 async function load(){setLoading(true);setError('');try{const r=await fetch('/api/materials');const d=await r.json() as {error:string;materials:Material[]};if(!r.ok){setNeedsLogin(r.status===401);throw Error(d.error||'Could not load materials.');}setItems([...builtInMaterials,...d.materials]);setNeedsLogin(false);}catch(e){setError(e instanceof Error?e.message:'Could not load materials.');}finally{setLoading(false);}}
 useEffect(()=>{load();const query=new URLSearchParams(window.location.search);const initialGrade=Number(query.get('grade'));if(initialGrade===1||initialGrade===2)setGrade(initialGrade);setRequestedUnit(query.get('unit')||'');setRequestedLesson(query.get('lesson')||'');},[]);
 useEffect(()=>{setImageZoom(100);setPdfReady(false);},[selected?.id]);
 useEffect(()=>{if(modal)dialog.current?.showModal();else dialog.current?.close();},[modal]);
 useEffect(()=>{if(deleting)deleteDialog.current?.showModal();else deleteDialog.current?.close();},[deleting]);
 useEffect(()=>{if(!toast)return;const t=setTimeout(()=>setToast(''),4000);return()=>clearTimeout(t);},[toast]);
 const counts=[items.length,items.filter(m=>m.grade===1).length,items.filter(m=>m.grade===2).length];
 const units=Array.from(new Set(items.filter(m=>!supplementalMaterials.includes(m)).map(m=>m.unit))).sort((a,b)=>!a?1:!b?-1:a.localeCompare(b,undefined,{numeric:true}));
 const filtered=useMemo(()=>items.filter(x=>(!grade||x.grade===grade)&&`${x.title} ${x.unit} ${x.lesson} ${x.filename} ${x.document?.officialAnswerKeyHref ? officialAnswerKeyLabel : ''}`.toLowerCase().includes(search.toLowerCase())).sort((a,b)=>sort==='title'?a.title.localeCompare(b.title,'ko'):sort==='unit'?a.unit.localeCompare(b.unit,undefined,{numeric:true})||a.lesson.localeCompare(b.lesson,undefined,{numeric:true}):b.created_at.localeCompare(a.created_at)),[items,grade,search,sort]);
 function openForm(m:Material|null=null){setEditing(m);setTitle(m?.title||'');setFormGrade(m?.grade||grade||2);setUnit(m?.unit||'');setLesson(m?.lesson||'');setFile(null);setFormError('');setProgress(0);setModal(true);}
 function chooseFile(f:File|undefined){if(!f)return;if(!f.name.toLowerCase().endsWith('.pdf')||f.size>80*1048576){setFormError('Choose a PDF under 80 MB.');return;}setFile(f);setFormError('');if(!title)setTitle(f.name.replace(/\.pdf$/i,'').replaceAll('_',' '));}
 async function save(e:React.FormEvent){e.preventDefault();setFormError('');if(!editing&&!file){setFormError('Choose a PDF.');return;}setBusy(true);try{
  if(editing){const r=await fetch(`/api/materials/${editing.id}`,{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({title,grade:formGrade,unit,lesson})});const d=await r.json() as {error:string;materials:Material[]};if(!r.ok)throw Error(d.error);if(selected?.id===editing.id)setSelected({...editing,title,grade:formGrade,unit,lesson});}
  else {await new Promise<void>((resolve,reject)=>{const q=new URLSearchParams({title,grade:String(formGrade),unit,lesson,filename:file!.name});const xhr=new XMLHttpRequest();xhr.open('POST',`/api/materials?${q}`);xhr.setRequestHeader('Content-Type','application/pdf');xhr.upload.onprogress=e=>{if(e.lengthComputable)setProgress(Math.round(e.loaded/e.total*100));};xhr.onerror=()=>reject(Error('Connection lost. Try again.'));xhr.onload=()=>{let d;try{d=JSON.parse(xhr.responseText);}catch{reject(Error('Could not save. Try again.'));return;}if(xhr.status>=200&&xhr.status<300)resolve();else reject(Error(d.error||'Could not save.'));};xhr.send(file!);});}
  setModal(false);setToast(editing?'Material updated.':'Material saved.');await load();
 }catch(e){setFormError(e instanceof Error?e.message:'Could not save.');}finally{setBusy(false);}}
 async function remove(){if(!deleting)return;setBusy(true);try{const r=await fetch(`/api/materials/${deleting.id}`,{method:'DELETE'});if(!r.ok){const d=await r.json() as {error:string;materials:Material[]};throw Error(d.error);}if(selected?.id===deleting.id)setSelected(null);setDeleting(null);setToast('Material deleted.');await load();}catch(e){setToast(e instanceof Error?e.message:'Could not delete.');}finally{setBusy(false);}}
 function renderMaterial(m:Material,blankNumber?:number){const translation=isTranslationMaterial(m);return <article className={`material-row ${selected?.id===m.id?'selected':''}`} key={m.id}><button className="material-open" onClick={()=>m.document?window.location.assign(m.document.href):m.blankTest?window.location.assign(m.blankTest.href):setSelected(m)}><span className={`file-icon tone-${m.grade}`}><>{m.book?<BookOpen size={25}/>:m.textbook?<ImageIcon size={25}/>:<FileText size={25}/>}</></span><span className="material-details"><span className="material-tags">High School {m.grade}{supplementalMaterials.includes(m)?' · Supplemental Reading':m.unit&&` · Unit ${m.unit}`}{m.lesson&&` · Lesson ${m.lesson}`}</span><strong style={m.book||blankNumber||isVocaTest(m)||translation||/^True or False Set \d+$/.test(m.title)||/^(?:Summary|General) Test(?:\s|$)/.test(m.title)?{fontWeight:700}:undefined}>{blankNumber?`Blank Test ${blankNumber}`:translation?'trans':m.title}</strong>{blankNumber&&(m.blankTest||m.title!==`Blank Test ${blankNumber}`)&&<span className="blank-test-row-title">{m.blankTest?.passageTitle||m.title}</span>}</span><ArrowUpRight size={19}/></button>
  {m.document?.officialAnswerKeyHref && (
   <a className="official-answer-link" lang="ko" href={m.document.officialAnswerKeyHref} aria-label={`${m.title} · ${officialAnswerKeyLabel}`}>
    {officialAnswerKeyLabel}
   </a>
  )}
  {!m.textbook&&!m.book&&!m.blankTest&&!m.document&&<div className="row-actions"><button title="Edit" aria-label={`${m.title} Edit`} onClick={()=>openForm(m)}><Pencil size={16}/></button><button title="Delete material" aria-label={`${m.title} delete`} onClick={()=>setDeleting(m)}><Trash2 size={16}/></button></div>}</article>;}
 function renderUnitMaterials(unitName:string,materialGrade:number){
  const unitMaterials=filtered.filter(m=>m.unit===unitName&&m.grade===materialGrade);
  const lessons=Array.from(new Set(unitMaterials.map(m=>m.lesson))).sort((a,b)=>a.localeCompare(b,undefined,{numeric:true}));
  return <div className="lesson-groups">{lessons.map(lessonName=>{
   const lessonSources=items.filter(m=>m.grade===materialGrade&&m.unit===unitName&&m.lesson===lessonName);
   const blankNumbers=lessonBlankNumbers(lessonSources);
   const lessonMaterials=unitMaterials.filter(m=>m.lesson===lessonName).sort((a,b)=>compareLessonMaterials(a,b,blankNumbers));
   const passage=lessonSources.find(m=>m.book)?.title||lessonSources.find(m=>m.textbook)?.title||lessonSources.find(m=>m.blankTest)?.blankTest?.passageTitle;
   return <details className="lesson-group" key={lessonName} open={!!search||(!!requestedUnit&&!!requestedLesson&&requestedUnit===unitName&&requestedLesson===lessonName)} aria-label={`Unit ${unitName} ${lessonName?`Lesson ${lessonName}`:'Other materials'}`}>
    <summary className="lesson-group-heading"><h3>{lessonName?`Lesson ${lessonName}`:'Other materials'}{passage&&<> · <span>{passage}</span></>}{((materialGrade===1&&gradeOneExamLessons.has(`${unitName}:${lessonName}`))||(materialGrade===2&&gradeTwoExamLessons.has(`${unitName}:${lessonName}`)))&&<span role="img" aria-label="On the exam" style={{color:'#dc2626',fontSize:'0.72em',marginInlineStart:'0.45em',verticalAlign:'0.12em'}}>●</span>}</h3><span>{lessonMaterials.length} materials</span><ChevronDown size={19}/></summary>
    <div className="material-list">{lessonMaterials.map(m=>renderMaterial(m,blankNumbers.get(m.id)))}</div>
   </details>;
  })}</div>;
 }
 function renderSupplementalReading(){
  const matches=supplementalMaterials.filter(material=>filtered.some(item=>item.id===material.id));
  if(!matches.length)return null;
  return <section className="unit-group" id="supplemental-reading" aria-label="High School 2 Supplemental Reading">
   <header className="unit-heading"><BookOpen size={19}/><h2>{!grade&&'High School 2 · '}Supplemental Reading</h2><span>{matches.length} materials</span></header>
   <div className="lesson-groups"><details className="lesson-group" open>
    <summary className="lesson-group-heading"><h3>{supplementalTitle}</h3><ChevronDown size={19}/></summary>
    <div className="material-list">{matches.map(m=>renderMaterial(m))}</div>
   </details></div>
  </section>;
 }
 const changeGrade=(g:number)=>{setGrade(g);setSearch('');setSelected(null);setRequestedUnit('');setRequestedLesson('');};
 if(selected?.book&&!readingText)return <BookReader key={selected.id} material={selected} onClose={()=>setSelected(null)} onSelect={m=>setSelected(m)} onReadText={()=>setReadingText(true)}/>;
 if(selected?.textbook)return <TextbookReader key={selected.id} material={selected} backLabel={selected.book?'Textbook':'Materials'} onClose={()=>selected.book?setReadingText(false):setSelected(null)}/>;
 return <div className="app-shell sidebar-free">
  <div className={`workspace ${selected?'with-preview':''}`}>
   <header className="topbar"><div><span className="topbar-path">Textbook library</span><span className="path-divider">/</span><span>{grade?`High School ${grade}`:'All materials'}</span></div><button className="primary small" onClick={()=>openForm()}><Plus size={17}/>Add material</button></header>
   <main className="main">
    <section className="intro"><h1>School Textbook<br/><span>Material</span><span className="title-dot">.</span></h1></section>
    <div className="grade-cards" role="group" aria-label="School year">{[1,2].map(g=><button key={g} className={`grade-card grade-${g} ${grade===g?'chosen':''}`} aria-label={`High School ${g} materials`} aria-pressed={grade===g} onClick={()=>changeGrade(g)}><div className="grade-card-top"><ArrowUpRight size={19}/></div><div className="grade-card-bottom"><strong>High School {g}</strong><span className="count">{counts[g]}<small> materials</small></span></div><div className="book-lines" aria-hidden="true"><i/><i/><i/></div></button>)}</div>
    <div className="book-collection-heading"><BookOpen size={25}/><div><strong>{grade?`On Point ${grade}`:'On Point 1 · On Point 2'}</strong></div><span>{textbookMaterials.filter(m=>!grade||m.grade===grade).length} lessons · {textbookMaterials.filter(m=>!grade||m.grade===grade).reduce((n,m)=>n+(m.book?.pages.length||0),0)} pages</span></div>
    <section className="collection" id="materials" aria-label="Materials">
     <div className="collection-heading"><h2>{grade?`High School ${grade} · Materials by unit`:'Materials by unit'} <span>{filtered.length}</span></h2>{grade>0?<button className="text-button" onClick={()=>changeGrade(0)}>Show all <ArrowRight size={14}/></button>:null}</div>
     <div className="tools"><label className="search"><Search size={18}/><input aria-label="Search materials" placeholder="Search title, unit or lesson" value={search} onChange={e=>setSearch(e.target.value)}/>{search&&<button aria-label="Clear search" onClick={()=>setSearch('')}><X size={15}/></button>}</label><label className="sort"><select aria-label="Sort materials" value={sort} onChange={e=>setSort(e.target.value)}><option value="new">Newest first</option><option value="title">Title</option><option value="unit">Unit</option></select><ChevronDown size={15}/></label></div>
     {error&&<div className="error-panel" role="alert"><p>{error}</p>{needsLogin?<a className="primary" href="/signin-with-chatgpt?return_to=%2F" target="_top">Sign in</a>:<button className="secondary" onClick={load}>Retry</button>}</div>}
     {loading&&items.length===0?<div className="empty loading"><LoaderCircle className="spin" size={26}/><p>Loading…</p></div>:filtered.length===0?<div className="empty"><div className="empty-illustration" aria-hidden="true"><div className="paper back"/><div className="paper front"><BookOpen size={32} strokeWidth={1.2}/><i/><i/><i/></div><span className="tiny-plus">+</span></div><h3>{search?'No matches':grade?'No materials for this year':'No materials yet'}</h3>{search?<button className="secondary" onClick={()=>setSearch('')}>Clear search</button>:<button className="empty-action" onClick={()=>openForm()}><Plus size={17}/> Add material <ArrowRight size={15}/></button>}</div>:<div className="unit-groups">{[1,2].filter(g=>!grade||g===grade).flatMap(g=>units.filter(unitName=>filtered.some(m=>m.unit===unitName&&m.grade===g)).map(unitName=><section className="unit-group" id={grade?`unit-${encodeURIComponent(unitName||'other')}`:`grade-${g}-unit-${encodeURIComponent(unitName||'other')}`} key={`${g}-${unitName}`} aria-label={`High School ${g} ${unitName?`Unit ${unitName}`:'Other materials'}`}><header className="unit-heading"><FolderOpen size={19}/><h2>{!grade&&`High School ${g} · `}{unitName?`Unit ${unitName}`:'Other materials'}</h2><span>{filtered.filter(m=>m.unit===unitName&&m.grade===g).length} materials</span></header>{renderUnitMaterials(unitName,g)}</section>))}{renderSupplementalReading()}</div>}
    </section>

   </main>
  </div>
  {selected&&<aside className="preview-panel" aria-label="Material preview">
   <header><button className="icon-button mobile-back" aria-label="Back to materials" onClick={()=>setSelected(null)}><ArrowLeft size={19}/></button><div><small>High School {selected.grade}{selected.unit&&` · Unit ${selected.unit}`}{selected.lesson&&` · Lesson ${selected.lesson}`}</small><h2>{selected.title}</h2>{selected.textbook&&<p className="textbook-subtitle">Passage · p. {selected.textbook.pages}</p>}</div><button className="icon-button" onClick={()=>setSelected(null)} aria-label="Close preview"><X size={20}/></button></header>
   <div className="preview-actions"><span>{selected.textbook?<ImageIcon size={14}/>:<FileText size={14}/>} {selected.textbook?'Photo':'PDF'} · {mb(selected.size)}</span><button type="button" className="primary small" data-school-print data-print-frame={selected.textbook?undefined:"material-pdf"} disabled={!selected.textbook&&!pdfReady}><Printer size={15}/>Print</button><a href={selected.textbook?.image||`/api/materials/${selected.id}?download=1`} download={selected.filename}><Download size={15}/>Download</a></div>
   {selected.textbook?<>
    <div className="image-toolbar" aria-label="Image zoom"><button className="icon-button" aria-label="Zoom out" disabled={imageZoom<=100} onClick={()=>setImageZoom(z=>Math.max(100,z-50))}><ZoomOut size={18}/></button><output aria-live="polite">{imageZoom}%</output><button className="icon-button" aria-label="Zoom in" disabled={imageZoom>=400} onClick={()=>setImageZoom(z=>Math.min(400,z+50))}><ZoomIn size={18}/></button><button className="fit-button" onClick={()=>setImageZoom(100)}><Maximize2 size={15}/>Fit to screen</button></div>
    <div className="textbook-image-view" tabIndex={0} aria-label="Textbook image"><img src={selected.textbook.image} alt={`High School ${selected.grade} Unit ${selected.unit}, Lesson ${selected.lesson}: ${selected.title} Passage ${selected.textbook.pages} pages`} style={{width:`${imageZoom}%`}}/></div>

   </>:<><iframe id="material-pdf" key={selected.id} onLoad={()=>setPdfReady(true)} title={`${selected.title} PDF`} src={`/api/materials/${selected.id}#view=FitH`}/></>}
  </aside>}
  <dialog ref={dialog} className="material-dialog" onCancel={e=>{if(busy)e.preventDefault();else setModal(false);}}><form onSubmit={save}><div className="dialog-heading"><div><h2>{editing?'Edit material':'Add material'}</h2></div><button type="button" className="icon-button" onClick={()=>setModal(false)} disabled={busy} aria-label="Close"><X size={21}/></button></div>
   {!editing&&<><input ref={fileInput} className="hidden" type="file" accept=".pdf,application/pdf" onChange={e=>chooseFile(e.target.files?.[0])}/><button type="button" className={`upload-zone ${file?'has-file':''}`} disabled={busy} onClick={()=>fileInput.current?.click()} onDragOver={e=>e.preventDefault()} onDrop={e=>{e.preventDefault();if(!busy)chooseFile(e.dataTransfer.files[0]);}}>{file?<FileText size={28}/>:<Upload size={28}/>}<strong>{file?file.name:'Choose or drop a PDF'}</strong><small>{file?`${mb(file.size)} · Change file`:'PDF · 80 MB maximum'}</small></button></>}
   <label className="field-label">School year <span>*</span></label><div className="grade-options">{[1,2].map(g=><button type="button" disabled={busy} key={g} className={formGrade===g?'checked':''} aria-pressed={formGrade===g} onClick={()=>setFormGrade(g)}><GraduationCap size={18}/>High School {g}{formGrade===g&&<Check size={16}/>}</button>)}</div>
   <label className="field-label" htmlFor="material-title">Title <span>*</span></label><input id="material-title" className="field" required maxLength={160} value={title} disabled={busy} onChange={e=>setTitle(e.target.value)}/>
   <div className="two-fields"><div><label className="field-label" htmlFor="material-unit">Unit </label><input id="material-unit" className="field" maxLength={30} value={unit} disabled={busy} onChange={e=>setUnit(e.target.value)}/></div><div><label className="field-label" htmlFor="material-lesson">Lesson </label><input id="material-lesson" className="field" maxLength={30} value={lesson} disabled={busy} onChange={e=>setLesson(e.target.value)}/></div></div>
   {formError&&<p className="form-error" role="alert">{formError}</p>}{busy&&!editing&&<div className="upload-progress"><progress max="100" value={progress}/><span>{progress===100?'Saving…':`Uploading ${progress}%`}</span></div>}
   <div className="dialog-footer"><button type="button" className="secondary" disabled={busy} onClick={()=>setModal(false)}>Cancel</button><button type="submit" className="primary" disabled={busy}>{busy?<LoaderCircle className="spin" size={17}/>:<Plus size={17}/>} {editing?'Save changes':'Save material'}</button></div>
  </form></dialog>
  <dialog ref={deleteDialog} className="material-dialog delete-dialog" onCancel={()=>setDeleting(null)}><h2>Delete this material?</h2><p>This will delete “{deleting?.title}” and its PDF.</p><div className="dialog-footer"><button className="secondary" disabled={busy} onClick={()=>setDeleting(null)}>Cancel</button><button className="danger" disabled={busy} onClick={remove}>{busy?'Deleting…':'Delete'}</button></div></dialog>
  {toast&&<div className="toast" role="status"><Check size={17}/>{toast}</div>}
 </div>;
}
