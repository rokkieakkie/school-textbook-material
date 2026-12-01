'use client';
import {Fragment,useRef,useState} from 'react';
import {ArrowLeft,ArrowRight,BookOpen,Printer,Check,Eye,EyeOff,LoaderCircle,Minus,Plus,Save,StickyNote} from 'lucide-react';
import {textbookMaterials,type Material} from './textbook-materials';
import {useMaterialNotes} from './use-material-notes';
import BookAnswerLayer from './book-answer-layer';
import {ImageWordLayer, PassageDictionary} from './passage-dictionary';
import type {ReactNode} from 'react';

export default function BookReader({material,onClose,onSelect,onReadText}:{material:Material;onClose:()=>void;onSelect:(material:Material)=>void;onReadText:()=>void}){
 const book=material.book!;
 const bookLabel=`On Point ${material.grade}`;
 const [pageIndex,setPageIndex]=useState(0),[zoom,setZoom]=useState(100),[showAnswers,setShowAnswers]=useState(true);
 const page=book.pages[pageIndex],noteKey=`page${pageIndex+1}`;
 const strip=page.vocabularyStrip;
 const stripHeight=strip ? strip.height-strip.top : 0;
 const top=useRef<HTMLDivElement>(null);
 const {notes,dirty,loaded,loading,saving,error,needsLogin,loadNotes,saveNotes,changeNote,flushNotes}=useMaterialNotes(material.id);
 async function leave(action:()=>void){if(await flushNotes())action();}
 function turnPage(index:number){setPageIndex(index);top.current?.scrollIntoView({block:'start'});}
 function readingPage(content: ReactNode){
  return page.section.startsWith('Passage') ? <PassageDictionary key={page.label} lessonId={material.id}>{content}</PassageDictionary> : content;
 }
 return <main className="reader-page book-reader" data-lesson={material.id}>
  <header className="reader-topbar"><button className="reader-back" onClick={()=>void leave(onClose)}><ArrowLeft size={18}/>Materials</button><span className="reader-brand"><BookOpen size={16}/>{bookLabel}</span><span className="reader-save-status" role="status">{loading?'Loading notes…':saving?<><LoaderCircle className="spin" size={14}/>Saving…</>:error?'Save not confirmed':dirty?'Unsaved':loaded?<><Check size={14}/>Saved</>:'Notes'}</span><button type="button" className="primary small" data-school-print><Printer size={15}/>Print</button><button className="primary small" disabled={!loaded||!dirty||saving} onClick={()=>void saveNotes()}><Save size={15}/>Save notes</button></header>
  <div className="book-content">
   <div className="book-heading"><div><div className="eyebrow">High School {material.grade} <span/> UNIT {material.unit} <span/> LESSON {material.lesson}</div><h1>{material.title}</h1></div>
    <label className="book-lesson-select">Unit / Lesson<select aria-label="Select unit and lesson" value={material.id} onChange={e=>{const next=textbookMaterials.find(m=>m.id===e.target.value);if(next)void leave(()=>onSelect(next));}}>{Array.from({length:12},(_,i)=><optgroup key={i+1} label={`Unit ${i+1}`}>{textbookMaterials.filter(m=>m.book&&m.grade===material.grade&&m.unit===String(i+1)).map(m=><option value={m.id} key={m.id}>Lesson {m.lesson} · {m.title}</option>)}</optgroup>)}</select></label>
   </div>
   <div className="book-toolbar" ref={top}>
    <div className="book-page-nav"><button aria-label="Previous page" disabled={pageIndex===0} onClick={()=>turnPage(pageIndex-1)}><ArrowLeft size={17}/></button><select aria-label="Select page" value={pageIndex} onChange={e=>turnPage(Number(e.target.value))}>{book.pages.map((p,i)=><option key={i} value={i}>{p.label} · {p.section}</option>)}</select><button aria-label="Next page" disabled={pageIndex===book.pages.length-1} onClick={()=>turnPage(pageIndex+1)}><ArrowRight size={17}/></button><span>{pageIndex+1} / {book.pages.length}</span></div>
    <div className="book-view-controls"><button className="book-answer-toggle" aria-pressed={showAnswers} onClick={()=>setShowAnswers(v=>!v)}>{showAnswers?<EyeOff size={16}/>:<Eye size={16}/>}{showAnswers?'Hide answers':'Show answers'}</button>{material.textbook&&<button className="book-text-link" onClick={()=>void leave(onReadText)}><BookOpen size={15}/>Passage and notes</button>}<div className="font-controls"><button aria-label="Zoom out" disabled={zoom<=100} onClick={()=>setZoom(z=>z-25)}><Minus size={15}/></button><output>{zoom}%</output><button aria-label="Zoom in" disabled={zoom>=200} onClick={()=>setZoom(z=>z+25)}><Plus size={15}/></button></div></div>
   </div>
   {error&&<div className="reader-error" role="alert"><span>{error}</span>{!loaded&&(needsLogin?<a href="/signin-with-chatgpt?return_to=%2F" target="_top">Sign in</a>:<button onClick={()=>void loadNotes()}>Retry</button>)}{loaded&&<button onClick={()=>void saveNotes()}>Retry save</button>}</div>}
   <div className="book-desk">
    <div className="book-page-scroll" tabIndex={0} aria-label={`${page.label} ${page.section}`}>
     {readingPage(<article className="book-paper" style={{width:`${zoom}%`}} key={pageIndex}>
      {page.fragments.map((fragment,i)=>showAnswers&&fragment.answerLayer?<div className="book-fragment" key={i}><BookAnswerLayer layer={fragment.answerLayer} label={`${material.title} · ${page.label} · ${page.section}`}/></div>:<div className="book-fragment" key={i} style={fragment.frame?{position:'relative',aspectRatio:fragment.frame.aspectRatio,overflow:'hidden'}:{position:'relative'}}>
       <img src={fragment.image} width={fragment.width} height={fragment.height} alt={`${material.title} · ${page.label} · ${page.section}${page.fragments.length>1?` (${i+1}/${page.fragments.length})`:''}`} decoding="async" style={fragment.frame?{position:'absolute',left:`${fragment.frame.base.left}%`,top:`${fragment.frame.base.top}%`,width:`${fragment.frame.base.width}%`,height:`${fragment.frame.base.height}%`}:undefined}/>
       <ImageWordLayer image={fragment.image} style={fragment.frame?{left:`${fragment.frame.base.left}%`,top:`${fragment.frame.base.top}%`,width:`${fragment.frame.base.width}%`,height:`${fragment.frame.base.height}%`}:undefined}/>
       {fragment.overlays.map((overlay,j)=><Fragment key={j}><img className="book-image-overlay" src={overlay.image} alt="Supplementary illustration" style={{left:`${overlay.left}%`,top:`${overlay.top}%`,width:`${overlay.width}%`,height:`${overlay.height}%`}}/><ImageWordLayer image={overlay.image} style={{left:`${overlay.left}%`,top:`${overlay.top}%`,width:`${overlay.width}%`,height:`${overlay.height}%`}}/></Fragment>)}
      </div>)}
      {strip&&<div className="book-vocabulary-strip" style={{aspectRatio:strip.width/stripHeight}}>
       <img src={strip.image} alt={strip.alt} width={strip.width} height={strip.height} style={{top:`${-100*strip.top/stripHeight}%`}}/>
       <ImageWordLayer image={strip.image} style={{top:`${-100*strip.top/stripHeight}%`,height:`${100*strip.height/stripHeight}%`}}/>
      </div>}
      <footer>{page.label}</footer>
     </article>)}
    </div>
    <aside className="book-note-column">
     <div className="paragraph-note"><label htmlFor="book-page-note"><StickyNote size={15}/>{page.label} notes</label><textarea id="book-page-note" aria-label={`${page.label} notes`} value={notes[noteKey]||''} maxLength={5000} disabled={!loaded} onChange={e=>changeNote(noteKey,e.target.value)}/><span className="note-character-count">{(notes[noteKey]||'').length.toLocaleString()} / 5,000</span></div>
     {page.answers.length>0&&<details className="book-answer-notes" key={pageIndex}><summary>Answer key and teacher notes</summary>{page.answers.map((answer,i)=><p key={i}>{answer}</p>)}</details>}
     {!!book.supplementaryNotes?.length&&<details className="book-answer-notes"><summary>Additional teacher notes</summary>{book.supplementaryNotes.map((text,i)=><p key={i}>{text}</p>)}</details>}
     <div className="book-page-info"><span>{page.section}</span></div>
    </aside>
   </div>
   <nav className="book-bottom-nav" aria-label="Pages"><button disabled={pageIndex===0} onClick={()=>turnPage(pageIndex-1)}><ArrowLeft size={17}/>Previous page</button><span>{page.label} · {pageIndex+1} / {book.pages.length}</span><button disabled={pageIndex===book.pages.length-1} onClick={()=>turnPage(pageIndex+1)}>Next page<ArrowRight size={17}/></button></nav>

  </div>
 </main>;
}
