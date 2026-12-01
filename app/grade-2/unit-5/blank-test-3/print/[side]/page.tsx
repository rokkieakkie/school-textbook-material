import {notFound} from 'next/navigation';
import LiesAnswerPrint from '../../../../../lies-answer-print';
import {TestSection} from '../../../../../blank-test-sheet';

export const metadata={title:'Print preview · Blank Test 3 | School Textbook Material'};
export default async function Page({params}:{params:Promise<{side:string}>}){
  const {side}=await params;
  if(side!=='questions'&&side!=='answers')notFound();
  if(side==='answers') return <>
    <link rel="stylesheet" href="/materials/print-preview.css?v=3" precedence="default"/>
    <link rel="stylesheet" href="/materials/the-value-of-lies/blank-answers/preview.css" precedence="default"/>
    <LiesAnswerPrint testNumber={3}/>
  </>;
  return <>
    <link rel="stylesheet" href="/materials/print-preview.css?v=3" precedence="default"/>
    <header className="material-preview-bar"><a href={'/grade-2/unit-5/blank-test-3'}>Back</a><h1>Print preview</h1><button type="button" data-school-print>Print</button></header>
    <main className="blank-test-reader" data-print={side}><TestSection testNumber={3}/></main>
  </>;
}
