import type {BlankTestNumber} from './lies-blank-test';

export default function LiesAnswerPrint({testNumber}:{testNumber:BlankTestNumber}) {
  const stem = '/materials/the-value-of-lies/blank-answers/blank-test-' + testNumber + '-answers';
  const reader = '/grade-2/unit-5/blank-test-' + testNumber;

  return <main className="lies-answer-print">
    <header className="material-preview-bar">
      <a href={reader + '#blank-test-answers'}>Back to answers</a>
      <h1>Blank Test {testNumber} · Answers</h1>
      <div>
        <a href={stem + '.pdf'} download>Save answer PDF</a>
        <button type="button" data-school-print>Print</button>
      </div>
    </header>
    <img className="lies-answer-paper" width="794" height="1123"
      src={stem + '.svg'} alt={'The Value of Lies · Blank Test ' + testNumber + '  answer key, questions 1–20.'}/>
  </main>;
}
