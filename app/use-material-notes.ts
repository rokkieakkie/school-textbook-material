'use client';
import {useEffect,useRef,useState} from 'react';
type Notes=Record<string,string>;
export function useMaterialNotes(materialId:string){
 const [notes,setNotes]=useState<Notes>({}),[saved,setSaved]=useState('{}'),[loaded,setLoaded]=useState(false),[loading,setLoading]=useState(true),[saving,setSaving]=useState(false),[error,setError]=useState(''),[needsLogin,setNeedsLogin]=useState(false);
 const notesRef=useRef<Notes>({}),savedRef=useRef('{}'),revision=useRef(0),pending=useRef<Promise<boolean>|null>(null),alive=useRef(true);
 const dirty=JSON.stringify(notes)!==saved;
 const url=`/api/materials/${materialId}/notes`;

 async function loadNotes(){
  setLoading(true);setError('');
  try{
   const response=await fetch(url,{cache:'no-store'});
   const data=await response.json() as {notes:Notes,revision:number,error?:string};
   if(!response.ok){setNeedsLogin(response.status===401);throw Error(data.error||'Could not load notes.');}
   if(!alive.current)return;
   revision.current=data.revision;notesRef.current=data.notes;savedRef.current=JSON.stringify(data.notes);
   setNotes(data.notes);setSaved(savedRef.current);setLoaded(true);setNeedsLogin(false);
  }catch(e){if(alive.current)setError(e instanceof Error?e.message:'Could not load notes.');}
  finally{if(alive.current)setLoading(false);}
 }
 useEffect(()=>{alive.current=true;void loadNotes();return()=>{alive.current=false;};},[materialId]);

 function saveNotes():Promise<boolean>{
  if(pending.current)return pending.current;
  if(!loaded)return Promise.resolve(false);
  const snapshot=JSON.stringify(notesRef.current);
  if(snapshot===savedRef.current)return Promise.resolve(true);
  setSaving(true);setError('');
  const task=(async()=>{
   try{
    const response=await fetch(url,{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify({notes:JSON.parse(snapshot),revision:revision.current})});
    const data=await response.json() as {revision:number,error?:string};
    if(!response.ok)throw Error(data.error||'Could not save notes.');
    revision.current=data.revision;savedRef.current=snapshot;
    if(alive.current)setSaved(snapshot);
    return true;
   }catch(e){if(alive.current)setError(e instanceof Error?e.message:'Could not save notes.');return false;}
   finally{pending.current=null;if(alive.current)setSaving(false);}
  })();
  pending.current=task;return task;
 }
 useEffect(()=>{
  if(!loaded||!dirty||saving||error)return;
  const timer=setTimeout(()=>{void saveNotes();},900);
  return()=>clearTimeout(timer);
 },[notes,saved,loaded,saving,error]);
 useEffect(()=>{
  if(!dirty)return;
  const warn=(event:BeforeUnloadEvent)=>{event.preventDefault();event.returnValue='';};
  window.addEventListener('beforeunload',warn);
  return()=>window.removeEventListener('beforeunload',warn);
 },[dirty]);
 function changeNote(key:string,value:string){const next={...notesRef.current,[key]:value};notesRef.current=next;setNotes(next);}
 async function flushNotes(){
  if(JSON.stringify(notesRef.current)!==savedRef.current){
   if(!await saveNotes())return false;
   if(JSON.stringify(notesRef.current)!==savedRef.current&&!await saveNotes())return false;
  }
  return true;
 }
 return {notes,dirty,loaded,loading,saving,error,needsLogin,loadNotes,saveNotes,changeNote,flushNotes};
}
