import {blankTestParagraphsByNumber,type BlankTestNumber} from './lies-blank-test';

export function TestSection({answers=false,hidden=false,testNumber=1}:{answers?:boolean;hidden?:boolean;testNumber?:BlankTestNumber}){
  const label=answers?'Answer Key':'Question Sheet';
  const blankTestParagraphs=blankTestParagraphsByNumber[testNumber];
  return <section className={`blank-test-section ${testNumber>1?'approved-blank-test ':''}${answers?'answer-section':'question-section'}`} id={answers?'blank-test-answers':'blank-test-questions'} role="region" aria-labelledby={answers?'test-answers-button':'test-questions-button'} hidden={hidden}>
    <div className="blank-section-heading"><h2>{label}</h2></div>
    {[0,1].map(page=><article className="blank-sheet-page" key={page} aria-label={`${label} · Page ${page+1}`}>
      <header className="blank-sheet-header"><div><span>High School 2 · UNIT 5 / LESSON 1</span><strong>{label}<span className="sheet-screen-count"> · {page+1} / 2</span></strong></div><h2>The Value of Lies</h2><p>Blank Test {testNumber} <span>{testNumber===1?'20 Keywords':`Set ${testNumber-1} · 20 Questions`}</span></p></header>
      {page===0&&<><div className="blank-student-fields"><span>Name: ____________________</span><span>Date: ______________</span><span>Score: _____ / 20</span></div><p className="blank-instructions">{answers?'Answers are underlined.':testNumber===3?'Fill in the blanks. Choose the correct option for 3 and 6.':'Complete each blank with a word or phrase.'}</p></>}
      <div className="blank-passage" lang="en">{blankTestParagraphs.slice(page*3,page*3+3).map((parts,index)=><div className="blank-paragraph" key={index}><span className="blank-paragraph-label">Paragraph {page*3+index+1}</span><p>{parts.map((part,i)=>part.number?<span className="cloze-slot" key={i}><span className="cloze-number">({part.number})</span>{part.choices?<span className="cloze-choice">[ {part.choices.map((choice,choiceIndex)=><span key={choice}>{choiceIndex>0?' / ':''}{answers&&choice===part.text?<u className="cloze-answer">{choice}</u>:choice}</span>)} ]</span>:answers?<u className="cloze-answer">{part.text}</u>:<span className={`cloze-line ${part.text.includes(' ')?'cloze-phrase':''}`} style={{width:`${Math.max(11,part.text.length+2)}ch`}} role="img" aria-label={`Blank ${part.number}`}>&nbsp;</span>}</span>:part.text)}</p></div>)}</div>
      <footer className="blank-sheet-footer"><span>School Textbook Material · Blank Test {testNumber}</span><span>{label} · {page+1} / 2</span></footer>
    </article>)}
  </section>;
}

