import type {Material} from './textbook-materials';

export const supplementalUnit = 'Supplemental Reading';
export const supplementalTitle = 'The Multitude of Benefits from Space Exploration';

const worksheets = [
  ['passage', 'Passage', '시험 범위 · Paragraphs 1–3'],
  ['trans', 'trans', '문장별 해석 연습 · Paragraphs 1–3 · 인쇄 · Word 다운로드'],
  ['blank-1', 'Blank Test 1', '20문항 · 문제용 + 답지용 · 인쇄'],
  ['blank-2', 'Blank Test 2', '20문항 · 문제용 + 답지용 · 인쇄'],
  ['true-false-1', 'True or False Set 1', '6문항 · 문제용 + 답지용 · 인쇄'],
  ['true-false-2', 'True or False Set 2', '6문항 · 문제용 + 답지용 · 인쇄'],
];

export const supplementalMaterials:Material[] = worksheets.map(([slug,title,description]) => ({
  id: 'grade-2-supplemental-space-' + slug,
  grade: 2, unit: supplementalUnit, lesson: '', title,
  filename: supplementalTitle + ' · Why Explore Space? · Unit 6 Lesson 1 · ' + title,
  size: 0, created_at: '2026-11-20T00:00:00+09:00',
  document: {href: '/materials/supplemental/space/' + slug + '.html', description},
}));
