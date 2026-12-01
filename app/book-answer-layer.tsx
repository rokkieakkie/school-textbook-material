import {Fragment,type CSSProperties} from 'react';
import {ImageWordLayer} from './passage-dictionary';
import type {AnswerLayer} from './textbook-materials';

export default function BookAnswerLayer({layer,label}:{layer:AnswerLayer;label:string}){
 const yScale=1/layer.aspectRatio;
 return <div className="book-annotated-fragment" style={{aspectRatio:layer.aspectRatio,'--fragment-height':`${100*yScale}%`} as CSSProperties} aria-label={`${label} · Textbook answers`}>
  {layer.pictures.map((picture,i)=><div className="book-answer-picture" key={i} style={{left:`${picture.left}%`,top:`${picture.top}%`,width:`${picture.width}%`,height:`${picture.height}%`}}><img src={picture.image} alt={`${label}${i?' · Supplementary illustration':''}`} style={{left:`${picture.crop.left}%`,top:`${picture.crop.top}%`,width:`${picture.crop.width}%`,height:`${picture.crop.height}%`}}/><ImageWordLayer image={picture.image} style={{left:`${picture.crop.left}%`,top:`${picture.crop.top}%`,width:`${picture.crop.width}%`,height:`${picture.crop.height}%`}}/></div>)}
  {layer.shapes.map((shape,i)=><Fragment key={i}>
   {(shape.fill!=='none'||shape.stroke!=='none')&&<svg className="book-answer-shape" viewBox={`0 0 100 ${100*yScale}`} aria-hidden="true">
    {shape.kind==='ellipse'?<ellipse cx={shape.left+shape.width/2} cy={(shape.top+shape.height/2)*yScale} rx={shape.width/2} ry={shape.height*yScale/2} fill={shape.fill} stroke={shape.stroke} strokeWidth={shape.strokeWidth}/>:shape.kind==='line'?<line x1={shape.left+(shape.flipH?shape.width:0)} y1={(shape.top+(shape.flipV?shape.height:0))*yScale} x2={shape.left+(shape.flipH?0:shape.width)} y2={(shape.top+(shape.flipV?0:shape.height))*yScale} stroke={shape.stroke} strokeWidth={shape.strokeWidth}/>:<rect x={shape.left} y={shape.top*yScale} width={shape.width} height={shape.height*yScale} fill={shape.fill} stroke={shape.stroke} strokeWidth={shape.strokeWidth}/>}
   </svg>}
   {!!shape.paragraphs?.length&&<div className="book-answer-text" style={{left:`${shape.left}%`,top:`${shape.top}%`,width:`${shape.width}%`,height:`${shape.height}%`,padding:shape.padding?.map(v=>`${v}cqw`).join(' '),justifyContent:shape.anchor==='ctr'?'center':shape.anchor==='b'?'flex-end':'flex-start'}}>
    {shape.paragraphs.map((paragraph,j)=><p key={j} style={{textAlign:paragraph.align==='ctr'?'center':paragraph.align==='r'?'right':'left'}}>{paragraph.runs.map((run,k)=><span key={k} style={{fontSize:run.size?`${run.size}cqw`:undefined,color:run.color,fontWeight:run.bold?700:400,fontStyle:run.italic?'italic':'normal',textDecoration:run.underline?'underline':undefined}}>{run.text}</span>)}</p>)}
   </div>}
  </Fragment>)}
 </div>;
}
