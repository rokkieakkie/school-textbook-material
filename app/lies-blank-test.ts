import {liesParagraphs} from './lies-passage';
import type {Material} from './textbook-materials';

// These are the exact 20 keywords in the demo approved by the teacher.
export const blankTestKeywords = [
  ['natural', 'survival'],
  ['distorting', 'vulnerable', 'attention', 'evaluate'],
  ['save face', 'dignity', 'social lubricant', 'white lies'],
  ['manipulate', 'responsibilities', 'financial transactions', 'guilt'],
  ['anxiety', 'compulsive', 'pathological', 'compensate', 'spectrum'],
  ['comfortable'],
];
export type BlankTestNumber = 1|2|3;
export type PassagePart = {text:string; number?:number; choices?:string[]};
let number=0;
export const blankTestParagraphs:PassagePart[][]=liesParagraphs.map((markedText,index)=>{
  const text=markedText.replace(/\*\*|==|[{}¹²³⁴⁵⁶⁷⁸]/g,'');
  let cursor=0;
  const parts:PassagePart[]=[];
  for(const keyword of blankTestKeywords[index]){
    const start=text.indexOf(keyword,cursor);
    if(start<0)throw new Error(`Blank Test 1 keyword missing: ${keyword}`);
    parts.push({text:text.slice(cursor,start)},{text:keyword,number:++number});
    cursor=start+keyword.length;
  }
  parts.push({text:text.slice(cursor)});
  return parts;
});
if(number!==20)throw new Error('Blank Test 1 must have exactly 20 blanks.');

// Approved two-set PDF demo. The existing Blank Test 1 is retained separately.
const approvedKeywords:Record<2|3, string[][]> = {
  2: [
    ['simplistically','crucial'],
    ['perverse','pretend','distract','rational','pointless','genuine benefit'],
    ['maintain','harmless','kindness'],
    ['predominantly','overwhelming','regretted'],
    ['moral','dissuade','habitually','exposed','inappropriate'],
    ['rely on'],
  ],
  3: [
    ['phenomenon','functioning'],
    ['be injured','guarantees','learning process','be believed'],
    ['weaknesses','pride','impress','bending the truth'],
    ['unfair advantages','emergencies','surveyed','personal relationships'],
    ['limbic system','escaped','claimed','desperately'],
    ['ability','turn off'],
  ],
};

function approvedParagraphs(testNumber:2|3):PassagePart[][] {
  let questionNumber=0;
  const paragraphs=liesParagraphs.map((markedText,index)=>{
    const text=markedText.replace(/\*\*|==|[{}¹²³⁴⁵⁶⁷⁸]/g,'');
    let cursor=0;
    const parts:PassagePart[]=[];
    for(const keyword of approvedKeywords[testNumber][index]){
      const start=text.indexOf(keyword,cursor);
      if(start<0)throw new Error(`Blank Test ${testNumber} keyword missing: ${keyword}`);
      const number=++questionNumber;
      const choices=testNumber===3&&number===3?['be injured','injure']:
        testNumber===3&&number===6?['be believed','believe']:undefined;
      parts.push({text:text.slice(cursor,start)},{text:keyword,number,...(choices?{choices}:{})});
      cursor=start+keyword.length;
    }
    parts.push({text:text.slice(cursor)});
    return parts;
  });
  if(questionNumber!==20)throw new Error(`Blank Test ${testNumber} must have exactly 20 questions.`);
  return paragraphs;
}

export const blankTestParagraphsByNumber:Record<BlankTestNumber,PassagePart[][]>={
  1:blankTestParagraphs,
  2:approvedParagraphs(2),
  3:approvedParagraphs(3),
};

export const blankTestMaterials:Material[]=[{
  id:'grade-2-unit-5-lesson-1-blank-test-1',
  title:'Blank Test 1',grade:2,unit:'5',lesson:'1',
  filename:'The Value of Lies - Blank Test 1',size:0,
  created_at:'2026-11-13T22:55:00+09:00',
  blankTest:{href:'/grade-2/unit-5/blank-test-1',questionCount:20,passageTitle:'The Value of Lies'},
},...[2,3].map((testNumber):Material=>({
  id:`grade-2-unit-5-lesson-1-blank-test-${testNumber}`,
  title:`Blank Test ${testNumber}`,grade:2,unit:'5',lesson:'1',
  filename:`The Value of Lies - Blank Test ${testNumber} - Set ${testNumber-1}`,size:0,
  created_at:'2026-11-15T16:00:00+09:00',
  blankTest:{href:`/grade-2/unit-5/blank-test-${testNumber}`,questionCount:20,passageTitle:`The Value of Lies · Set ${testNumber-1}`},
}))];
