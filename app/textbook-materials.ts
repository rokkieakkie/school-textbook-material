import {spaceParagraphs,spaceVocabulary} from './space-passage';
import {liesParagraphs,liesVocabulary,liesQuestionSets} from './lies-passage';
import onpointBook from './onpoint-book.json';
import onpoint1Book from './onpoint1-book.json';

type ImagePlacement={left:number;top:number;width:number;height:number};
export type AnswerLayer={aspectRatio:number;pictures:(ImagePlacement&{image:string;crop:ImagePlacement})[];shapes:(ImagePlacement&{kind:string;fill:string;stroke:string;strokeWidth:number;flipH:boolean;flipV:boolean;anchor?:string;padding?:number[];paragraphs?:{align:string;runs:{text:string;size:number;color:string;bold:boolean;italic:boolean;underline:boolean}[]}[]})[]};
export type BookFragment={image:string;width:number;height:number;overlays:(ImagePlacement&{image:string})[];frame:{aspectRatio:number;base:ImagePlacement}|null;answerLayer?:AnswerLayer};
export type BookPage={label:string;section:string;fragments:BookFragment[];answers:string[];sourceSlides:number[];vocabularyStrip?:{image:string;width:number;height:number;top:number;alt:string}};
export type BookLesson={id:string;unit:string;lesson:string;title:string;filename:string;size:number;sourceFileId:string;pages:BookPage[];supplementaryNotes?:string[]};

export type QuestionSet = {number:number; pages:string; questions:{prompt:string; options:string[]}[]};
export type Material = {
  id: string;
  title: string;
  grade: number;
  unit: string;
  lesson: string;
  filename: string;
  size: number;
  created_at: string;
  blankTest?: {href:string; questionCount:number; passageTitle:string};
  document?: {href:string;description:string;officialAnswerKeyHref?:string};
  book?: BookLesson;
  textbook?: {
    image: string; pages: string;
    paragraphs: string[]; vocabulary: string[][];
    questionSets?: QuestionSet[];
    questionPhoto?: {image:string; pages:string};
  };
};

// Original textbook photographs supplied for this private school archive.
const readingMaterials: Material[] = [{
  id: 'grade-2-unit-5-lesson-1-textbook',
  title: 'The Value of Lies',
  grade: 2,
  unit: '5',
  lesson: '1',
  filename: 'Unit_5_Lesson_1_The_Value_of_Lies_Textbook.jpg',
  size: 1284247,
  created_at: '2026-11-13T19:25:00+09:00',
  textbook: {
    image: '/materials/grade-2-unit-5-lesson-1-textbook.jpg',
    pages: '74–75',
    paragraphs: liesParagraphs,
    vocabulary: liesVocabulary,
    questionSets: liesQuestionSets,
    questionPhoto: {image:'/materials/grade-2-unit-5-lesson-1-questions.jpg',pages:'76–77'},
  },
}, {
  id: 'grade-2-unit-6-lesson-1-textbook',
  title: 'Why Explore Space?',
  grade: 2,
  unit: '6',
  lesson: '1',
  filename: 'Unit_6_Lesson_1_Why_Explore_Space_Textbook.jpg',
  size: 712445,
  created_at: '2026-11-13T00:00:00+09:00',
  textbook: {
    image: '/materials/grade-2-unit-6-lesson-1-textbook.jpg',
    pages: '90–91',
    paragraphs: spaceParagraphs,
    vocabulary: spaceVocabulary,
  },
}];

export const textbookMaterials:Material[]=([...onpointBook,...onpoint1Book] as BookLesson[]).map(book=>({
  id:book.id,title:book.title,grade:book.id.startsWith('grade-1-')?1:2,unit:book.unit,lesson:book.lesson,
  filename:book.filename,size:book.size,created_at:'2026-11-13T20:00:00+09:00',
  textbook:readingMaterials.find(m=>m.id===book.id)?.textbook,
  book,
}));
