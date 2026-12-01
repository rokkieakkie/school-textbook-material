'use client';
import {useState} from 'react';
import {InlineWords, PassageDictionary} from './passage-dictionary';
import {useMaterialNotes} from './use-material-notes';
import {ArrowLeft,BookOpen,Printer,ListChecks,Download,Image as ImageIcon,Minus,Plus,Save,Check,LoaderCircle,StickyNote,ZoomIn,ZoomOut,Maximize2} from 'lucide-react';
import type {Material} from './textbook-materials';

function StyledParagraph({text}:{text:string}){
 return <>{text.split(/(==[^=]+==|\*\*[^*]+\*\*|\*[^*]+\*|\{[^}]+\}|[¹²³⁴⁵⁶⁷⁸])/g).map((part,i)=>part.startsWith('==')?<mark key={i}><StyledParagraph text={part.slice(2,-2)}/></mark>:part.startsWith('**')?<strong key={i}><InlineWords text={part.slice(2,-2)}/></strong>:part.startsWith('*')?<em key={i}><InlineWords text={part.slice(1,-1)}/></em>:part.startsWith('{')?<span className="textbook-blue" key={i}><InlineWords text={part.slice(1,-1)}/></span>:/^[¹²³⁴⁵⁶⁷⁸]$/.test(part)?<sup key={i}>{'¹²³⁴⁵⁶⁷⁸'.indexOf(part)+1}</sup>:<InlineWords key={i} text={part}/>)}</>;
}

export default function TextbookReader({material,onClose,backLabel='Materials'}:{material:Material,onClose:()=>void,backLabel?:string}){
 const [mode,setMode]=useState<'text'|'questions'|'photo'>('text'),[fontSize,setFontSize]=useState(20),[zoom,setZoom]=useState(100),[photoIndex,setPhotoIndex]=useState(0);
 const textbook=material.textbook!;
 const photos=[{image:textbook.image,pages:textbook.pages,label:'Passage'},...(textbook.questionPhoto?[{...textbook.questionPhoto,label:'Questions'}]:[])];
 const photo=photos[photoIndex]||photos[0];
 const {notes,dirty,loaded,loading,saving,error,needsLogin,loadNotes,saveNotes,changeNote,flushNotes}=useMaterialNotes(material.id);
 async function closeReader(){if(await flushNotes())onClose();}

 return <main className="reader-page" data-lesson={material.id}>
  <header className="reader-topbar"><button className="reader-back" onClick={()=>void closeReader()}><ArrowLeft size={18}/>{backLabel}</button><span className="reader-brand"><BookOpen size={16}/>School Textbook Material</span><span className="reader-save-status" role="status">{loading?'Loading notes…':saving?<><LoaderCircle className="spin" size={14}/>Saving…</>:error?'Save not confirmed':dirty?'Unsaved':loaded?<><Check size={14}/>Saved</>:'Notes'}</span><button type="button" className="primary small" data-school-print><Printer size={15}/>Print</button><button className="primary small" disabled={!loaded||!dirty||saving} onClick={()=>void saveNotes()}><Save size={15}/>Save notes</button></header>
  <div className="reader-content">
   <section className="reader-heading"><div className="eyebrow">High School {material.grade} <span/> UNIT {material.unit} <span/> LESSON {material.lesson}</div><h1>{material.title}</h1><p>Passage <span>p. {textbook.pages}</span>{textbook.questionPhoto&&<span>Questions p. {textbook.questionPhoto.pages}</span>}</p></section>
   <div className="reader-controls"><div className="reader-tabs" role="group" aria-label="Reading view"><button aria-pressed={mode==='text'} onClick={()=>setMode('text')}><BookOpen size={16}/>Reading</button><>{textbook.questionSets&&<button aria-pressed={mode==='questions'} onClick={()=>setMode('questions')}><ListChecks size={16}/>Questions</button>}</><button aria-pressed={mode==='photo'} onClick={()=>setMode('photo')}><ImageIcon size={16}/>Original image</button></div>{mode!=='photo'?<div className="font-controls"><span>Text size</span><button aria-label="Smaller text" disabled={fontSize<=18} onClick={()=>setFontSize(s=>s-2)}><Minus size={15}/></button><output aria-live="polite">{fontSize}</output><button aria-label="Larger text" disabled={fontSize>=26} onClick={()=>setFontSize(s=>s+2)}><Plus size={15}/></button></div>:<div className="font-controls"><button aria-label="Zoom out" disabled={zoom<=100} onClick={()=>setZoom(z=>z-50)}><ZoomOut size={18}/></button><output>{zoom}%</output><button aria-label="Zoom in" disabled={zoom>=400} onClick={()=>setZoom(z=>z+50)}><ZoomIn size={18}/></button><button aria-label="Fit to screen" onClick={()=>setZoom(100)}><Maximize2 size={17}/></button><a className="reader-original-download" href={photo.image} download={photo.image.split('/').pop()}><Download size={16}/>Download</a></div>}</div>
   {error&&<div className="reader-error" role="alert"><span>{error}</span>{!loaded&&(needsLogin?<a href="/signin-with-chatgpt?return_to=%2F" target="_top">Sign in</a>:<button onClick={()=>void loadNotes()}>Retry</button>)}{loaded&&<button onClick={()=>void saveNotes()}>Retry save</button>}</div>}
   {mode==='text'?<PassageDictionary lessonId={material.id}>
    <div className="reading-column-headings"><span>READING PASSAGE</span><span><StickyNote size={15}/>Notes</span></div>
    <div className="reading-body" style={{'--reading-size':`${fontSize}px`} as React.CSSProperties}>{textbook.paragraphs.map((paragraph,i)=><section className="reading-row" key={i} aria-label={`Paragraph ${i+1}`}>
     <div className="reading-paragraph"><span className="paragraph-number" aria-label={`Paragraph ${i+1}`}>{String(i+1).padStart(2,'0')}</span><p lang="en"><StyledParagraph text={paragraph}/></p></div>
     <div className="paragraph-note"><label htmlFor={`note-${i+1}`}><StickyNote size={14}/>Paragraph {i+1} notes</label><textarea id={`note-${i+1}`} aria-label={`Paragraph ${i+1} notes`} maxLength={5000} disabled={!loaded} value={notes[`p${i+1}`]||''} onChange={e=>changeNote(`p${i+1}`,e.target.value)}/><span className="note-character-count">{(notes[`p${i+1}`]||'').length.toLocaleString()} / 5,000</span></div>
    </section>)}</div>
    <details className="reader-vocabulary"><summary>Vocabulary <span>{textbook.vocabulary.length} words</span></summary><dl>{textbook.vocabulary.map(([word,pos,meaning],i)=><div key={word}><dt><sup>{i+1}</sup> <strong>{word}</strong> <em>{pos}</em></dt><dd>{meaning}</dd></div>)}</dl></details>
   </PassageDictionary>:mode==='questions'?<section className="reader-questions" style={{'--reading-size':`${fontSize}px`} as React.CSSProperties}>
    <div className="question-intro"><h2>Focus on Content</h2><p>Line numbers refer to the original textbook.</p></div>
    {textbook.questionSets?.map(set=><section className="question-set" key={set.number} aria-label={`Question set ${set.number}`}>
     <header><span>{set.number}</span><h3>Choose the best answer.</h3><small>p. {set.pages}</small></header>
     <ol className="question-list">{set.questions.map((question,i)=><li key={i}>
      <p lang="en"><StyledParagraph text={question.prompt}/></p>
      <ol type="a" lang="en" className="question-options">{question.options.map((option,j)=><li key={j}>{option}</li>)}</ol>
     </li>)}</ol>
    </section>)}
   </section>:<>
    {photos.length>1&&<div className="photo-selector" role="group" aria-label="Source page">{photos.map((item,i)=><button key={item.image} aria-pressed={photoIndex===i} onClick={()=>{setPhotoIndex(i);setZoom(100);}}>{item.label} <span>p. {item.pages}</span></button>)}</div>}
    <div className="reader-photo" tabIndex={0} aria-label="Original image"><img src={photo.image} alt={`${material.title} ${photo.label} original ${photo.pages} pages`} style={{width:`${zoom}%`}}/></div>
   </>}

  </div>
 </main>;
}
