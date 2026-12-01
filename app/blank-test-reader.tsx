'use client';
import {useEffect,useState} from 'react';
import {ArrowLeft,BookOpen,Printer} from 'lucide-react';
import {TestSection} from './blank-test-sheet';
import type {BlankTestNumber} from './lies-blank-test';

type TestPage='questions'|'answers';

export default function BlankTestReader({testNumber=1}:{testNumber?:BlankTestNumber}){
  const [page,setPage]=useState<TestPage>('questions');
  useEffect(()=>{const sync=()=>setPage(/answers$/.test(window.location.hash)?'answers':'questions');sync();window.addEventListener('hashchange',sync);return()=>window.removeEventListener('hashchange',sync);},[]);
  function select(part:TestPage){setPage(part);history.replaceState(null,'',part==='answers'?'#blank-test-answers':window.location.pathname+window.location.search);}
  return <main className="blank-test-reader" data-print={page}>
    <header className="blank-test-toolbar"><a href="/?grade=2&unit=5&lesson=1#unit-5" className="reader-back"><ArrowLeft size={17}/>Unit 5 · Lesson 1</a><span className="blank-test-brand"><BookOpen size={16}/>Blank Test {testNumber}</span><div className="blank-print-buttons"><button type="button" className="primary small" data-school-print><Printer size={15}/>Print</button></div></header>
    <div className="blank-test-intro"><div className="eyebrow">High School 2 <span/> UNIT 5 <span/> LESSON 1</div><h1>Blank Test {testNumber}</h1><p>The Value of Lies · {testNumber===1?'20 keywords':`Set ${testNumber-1} · 20 questions`}</p><nav aria-label="Worksheet view"><button type="button" className={page==='questions'?'primary small':'secondary small'} id="test-questions-button" aria-pressed={page==='questions'} aria-controls="blank-test-questions" onClick={()=>select('questions')}>Questions</button><button type="button" className={page==='answers'?'primary small':'secondary small'} id="test-answers-button" aria-pressed={page==='answers'} aria-controls="blank-test-answers" onClick={()=>select('answers')}>Answers</button></nav></div>
    <TestSection testNumber={testNumber} hidden={page!=='questions'}/>
    <TestSection testNumber={testNumber} answers hidden={page!=='answers'}/>
  </main>;
}
