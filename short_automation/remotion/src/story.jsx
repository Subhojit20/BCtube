import {GlossCaption, FittedText} from "./gloss-caption";
import {Creature} from "./creature";
import React from "react";

// Illustrations are schematic. Labels are supplied by the storyboard.
const colors = {
  story_timeline: ["#211a31", "#47334a", "#f3bb76"],
  story_comparison: ["#111e37", "#263e5b", "#68d9e8"],
  story_creature: ["#061827", "#123c52", "#71f5c8"],
  story_anatomy: ["#191d35", "#34405e", "#c5abff"],
  story_process: ["#10282c", "#245057", "#84e4bb"],
  story_reveal: ["#182039", "#304367", "#ffd083"]
};
const fit = (s, max) => String(s || "").length > max ? String(s).slice(0,max-1) + "…" : String(s || "");
const label = (s, x, y, color, size=20) =>
  <FittedText x={x} y={y} textAnchor="middle" size={size} width={Math.min(190, 2*Math.min(x-20,520-x))} fill={color}>{s}</FittedText>;
const glow = (x,y,r,c) => <g><circle cx={x} cy={y} r={r*1.5} fill={c} opacity=".08"/><circle cx={x} cy={y} r={r} fill={c} opacity=".2"/><circle cx={x} cy={y} r={r*.52} fill={c}/></g>;

export const StoryScene = ({scene, frame, caption, activeWord}) => {
  const t = frame / 30, p = Math.min(1, frame / Math.max(1,scene.frames-1));
  const [bg, mid, accent] = colors[scene.kind] || colors.story_reveal;
  const labels = scene.labels || [];
  const active = Math.min(Math.max(0, labels.length-1), Math.floor(p * Math.max(1,labels.length)));
  const head = fit(scene.headline || scene.topic, 52);
  const headWords = head.split(" ");
  const lines = [""];
  headWords.forEach(w => {
    const i = lines.length-1;
    if ((lines[i] + " " + w).trim().length > 25 && lines[i]) lines.push(w);
    else lines[i] = (lines[i] + " " + w).trim();
  });
  return <svg viewBox="0 0 540 960" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <linearGradient id="storyBg" x2=".8" y2="1"><stop stopColor={bg}/><stop offset="1" stopColor={mid}/></linearGradient>
      <radialGradient id="storyHalo"><stop stopColor={accent} stopOpacity=".26"/><stop offset="1" stopColor={accent} stopOpacity="0"/></radialGradient>
      <clipPath id="storyClip"><rect x="0" y="185" width="540" height="485"/></clipPath>
    </defs>
    <rect width="540" height="960" fill="url(#storyBg)"/>
    <g fontFamily="DejaVu Sans, sans-serif">
      <text x="30" y="47" fontSize="15" letterSpacing="3" fill={accent} fontWeight="bold">{String(scene.category || "STORY").toUpperCase()}</text>
      <text x="510" y="47" textAnchor="end" fontSize="17" fill="#c1cbd8">{String(scene.index+1).padStart(2,"0")}</text>
      {lines.slice(0,3).map((l,i)=><FittedText key={i} x="30" y={94+i*34} size={l.length>23?27:30} width={480} fontWeight="bold" fill="#fff8e9">{l}</FittedText>)}
      <g clipPath="url(#storyClip)">
        {scene.imageData && <g transform={"translate(270 427) scale("+(1+p*.09)+") translate(-270 -427)"}>
          <image href={scene.imageData} x="0" y="185" width="540" height="485" preserveAspectRatio="xMidYMid slice"/>
        </g>}
        <g style={{display: scene.imageData ? "none" : undefined}}>
        <ellipse cx="270" cy="420" rx="275" ry="250" fill="url(#storyHalo)"/>
        {Array.from({length:42},(_,i)=><circle key={i} cx={(i*83+37)%540} cy={190+((i*67+t*7)%470)} r={1+i%3*.55} fill={accent} opacity={.09+(i%4)*.05}/>)}
        {scene.kind === "story_timeline" ? <g>
          <path d="M110 224 V624" stroke="#ffffff" strokeOpacity=".25" strokeWidth="4"/>
          <path d={"M110 224 V"+(224+400*p)} stroke={accent} strokeWidth="5"/>
          {labels.map((l,i)=>{const y=270+i*340/Math.max(1,labels.length-1);return <g key={i}>
            <circle cx="110" cy={y} r={i===active?19:11} fill={i<=active?accent:mid} stroke={accent} strokeWidth="3"/>
            <path d={"M133 "+y+" H165"} stroke={accent} opacity=".6"/>
            <FittedText x="180" y={y+7} size={l.length>21?17:21} width={330} fill={i===active?"white":"#c1cbd8"} fontWeight={i===active?"bold":"normal"}>{fit(l,28)}</FittedText>
          </g>})}
        </g> : scene.kind === "story_creature" ? <g>
          <Creature type={scene.creatureType || "fish"} t={t} accent={accent} mid={mid}/>
          {labels.slice(0,2).map((l,i)=>label(l, i?405:130, i?615:238,accent,18))}
        </g> : scene.kind === "story_comparison" ? <g>
          {[0,1].map(i=><g key={i}>
            <rect x={24+i*252} y={260-8*(active===i?1:0)} width="240" height="345" rx="24" fill={bg} stroke={active===i?accent:"#ffffff44"} strokeWidth={active===i?4:2}/>
            <g transform={"translate("+(144+i*252)+" 405)"}>
              {i===0 ? <><circle r="62" fill={mid} stroke={accent} strokeWidth="3"/><circle r={25+6*Math.sin(t*2)} fill={accent}/></> :
                Array.from({length:6},(_,j)=><circle key={j} cx={50*Math.cos(j*Math.PI/3+t*.35)} cy={50*Math.sin(j*Math.PI/3+t*.35)} r="13" fill={accent}/>)}
            </g>
            {label(labels[i] || (i?"B":"A"),144+i*252,550,"white",20)}
          </g>)}
        </g> : scene.kind === "story_anatomy" ? <g>
          <g transform={"translate(270 410) rotate("+ (4*Math.sin(t)) +")"}>
            <ellipse rx="95" ry="142" fill={bg} stroke={accent} strokeWidth="4"/>
            {[.75,.5,.25].map((v,i)=><ellipse key={i} rx={95*v} ry={142*v} fill="none" stroke={accent} strokeWidth="2" opacity=".7"/>)}
            {glow(0,0,13,accent)}
          </g>
          {labels.slice(0,3).map((l,i)=><g key={i}>
            <path d={"M"+(i%2?352:188)+" "+(320+i*95)+" H"+(i%2?395:145)} stroke={accent} strokeWidth="2"/>
            {label(l,i%2?435:103,310+i*95,accent,16)}
          </g>)}
        </g> : scene.kind === "story_process" ? <g>
          {labels.map((l,i)=>{const n=Math.max(1,labels.length), y=250+i*340/Math.max(1,n-1); return <g key={i}>
            {i<n-1 && <path d={"M270 "+(y+28)+" V"+(y+340/Math.max(1,n-1)-28)} stroke={accent} strokeWidth="3" strokeDasharray="6 6"/>}
            <rect x="75" y={y-27} width="390" height="55" rx="20" fill={bg} stroke={i===active?accent:"#ffffff55"} strokeWidth="3"/>
            <circle cx="108" cy={y} r="16" fill={i<=active?accent:mid}/>
            <text x="108" y={y+6} textAnchor="middle" fontSize="16" fill={bg}>{i+1}</text>
            {label(l,285,y+7,"white",21)}
          </g>})}
        </g> : <g>
          <g transform={"translate(270 415) scale("+(.9+.07*Math.sin(t*2))+")"}>
            {[135,105,75,45].map((r,i)=><circle key={r} r={r} fill={i===3?accent:"none"} stroke={accent} strokeWidth="3" opacity={.35+i*.18}/>)}
          </g>
          {labels.slice(0,3).map((l,i)=>label(l,270,590+i*23,accent,17))}
        </g>}
        </g>
      </g>
      <GlossCaption scene={scene} frame={frame} caption={caption} activeWord={activeWord}/>

      <rect x="30" y="875" width="480" height="5" rx="2" fill="#ffffff33"/>
      <rect x="30" y="875" width={480*p} height="5" rx="2" fill={accent}/>
    </g>
  </svg>;
};
