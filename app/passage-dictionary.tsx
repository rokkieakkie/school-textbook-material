'use client';

import {createContext, Fragment, useContext, useEffect, useLayoutEffect, useRef, useState} from 'react';
import type {CSSProperties, KeyboardEvent, ReactNode} from 'react';

type WordBox = [word: string, left: number, top: number, width: number, height: number];
type LessonDictionary = {
  meanings: Record<string, string>;
  images: Record<string, {size: [number, number]; words: WordBox[]}>;
};
type Selection = {word: string; meaning: string; anchor: HTMLElement};

const Dictionary = createContext<LessonDictionary | null>(null);
const lessons = new Map<string, Promise<LessonDictionary>>();
const normalize = (word: string) => word.toLowerCase().replaceAll('’', "'").replace(/[‐‑]/g, '-');

function loadLesson(url: string) {
  const existing = lessons.get(url);
  if (existing) return existing;
  const request = fetch(url).then(async response => {
    if (!response.ok) throw new Error('Dictionary unavailable');
    return await response.json() as LessonDictionary;
  }).catch(error => {
    lessons.delete(url);
    throw error;
  });
  lessons.set(url, request);
  return request;
}

function Definition({selection, close}: {selection: Selection; close: () => void}) {
  const panel = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    function place() {
      if (!panel.current) return;
      const anchor = selection.anchor.getBoundingClientRect();
      const popup = panel.current.getBoundingClientRect();
      if (!selection.anchor.isConnected || anchor.bottom < 0 || anchor.top > window.innerHeight) {
        close();
        return;
      }
      const left = Math.max(8, Math.min(anchor.left, window.innerWidth - popup.width - 8));
      const below = anchor.bottom + 7;
      const top = below + popup.height <= window.innerHeight - 8 ? below : Math.max(8, anchor.top - popup.height - 7);
      Object.assign(panel.current.style, {left: left + 'px', top: top + 'px'});
    }
    function outside(event: Event) {
      const target = event.target as Node;
      if (!panel.current?.contains(target) && !selection.anchor.contains(target)) close();
    }
    function escape(event: globalThis.KeyboardEvent) {
      if (event.key === 'Escape') { close(); selection.anchor.focus({preventScroll: true}); }
    }
    place();
    document.addEventListener('pointerdown', outside);
    document.addEventListener('focusin', outside);
    document.addEventListener('keydown', escape);
    window.addEventListener('resize', place);
    window.addEventListener('scroll', place, true);
    return () => {
      document.removeEventListener('pointerdown', outside);
      document.removeEventListener('focusin', outside);
      document.removeEventListener('keydown', escape);
      window.removeEventListener('resize', place);
      window.removeEventListener('scroll', place, true);
    };
  }, [selection, close]);

  return <div className="word-definition" ref={panel}>
    <div role="status"><strong lang="en">{selection.word}</strong><p>{selection.meaning}</p></div>
    <button type="button" aria-label="Close definition" onClick={() => { close(); selection.anchor.focus({preventScroll: true}); }}>×</button>
  </div>;
}

export function PassageDictionary({lessonId, children}: {lessonId: string; children: ReactNode}) {
  const [data, setData] = useState<LessonDictionary | null>(null);
  const [failed, setFailed] = useState(false);
  const [attempt, retry] = useState(0);
  const [selection, select] = useState<Selection | null>(null);
  useEffect(() => {
    let current = true;
    setFailed(false);
    loadLesson('/materials/dictionary/' + lessonId + '.json').then(result => {
      if (current) setData(result);
    }).catch(() => { if (current) setFailed(true); });
    return () => { current = false; };
  }, [lessonId, attempt]);

  return <Dictionary.Provider value={data}><div className="passage-lookup" onClick={event => {
    const anchor = (event.target as Element).closest<HTMLElement>('[data-lookup-word]');
    const word = anchor?.dataset.lookupWord;
    const meaning = word && data?.meanings[normalize(word)];
    if (anchor && word && meaning) select(current => current?.anchor === anchor ? null : {anchor, word, meaning});
  }}>
    {failed && <div className="passage-lookup-hint" role="alert"><>Could not load definitions. <button type="button" onClick={() => retry(n => n + 1)}>Retry</button></></div>}
    {children}
    {selection && <Definition selection={selection} close={() => select(null)}/>}
  </div></Dictionary.Provider>;
}

function navigateWords(event: KeyboardEvent<HTMLSpanElement>) {
  if (!['ArrowRight', 'ArrowLeft'].includes(event.key)) return;
  const target = event.target as HTMLButtonElement;
  const next = event.key === 'ArrowRight' ? target.nextElementSibling : target.previousElementSibling;
  if (next instanceof HTMLButtonElement) {
    event.preventDefault();
    next.focus();
  }
}

export function ImageWordLayer({image, style}: {image: string; style?: CSSProperties}) {
  const data = useContext(Dictionary)?.images[image.split('/').pop()!];
  if (!data) return null;
  const [w, h] = data.size;
  return <span className="image-word-layer" style={style} onKeyDown={navigateWords} onFocus={event => {
    const target = event.target as HTMLButtonElement;
    const previous = event.currentTarget.querySelector<HTMLElement>('[tabindex="0"]');
    if (previous) previous.tabIndex = -1;
    target.tabIndex = 0;
  }}>
    {data.words.map(([word, x, y, width, height], i) =>
      <button type="button" key={i} tabIndex={i === 0 ? 0 : -1} aria-label={word} lang="en" data-lookup-word={word}
        style={{left: 100*x/w+'%', top: 100*y/h+'%', width: 100*width/w+'%', height: 100*height/h+'%'}}/>
    )}
  </span>;
}

export function InlineWords({text}: {text: string}) {
  const data = useContext(Dictionary);
  if (!data) return text;
  return <>{text.split(/([A-Za-z]+(?:['’‐‑-][A-Za-z]+)*)/g).map((part, index) =>
    index % 2 && data.meanings[normalize(part)]
      ? <button key={index} type="button" className="inline-dictionary-word" data-lookup-word={part}>{part}</button>
      : <Fragment key={index}>{part}</Fragment>
  )}</>;
}
