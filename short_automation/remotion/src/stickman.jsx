import React from "react";
import {Creature} from "./creature";
import {Prop} from "./cinematic";
import {GlossCaption, FittedText} from "./gloss-caption";

const ink="#20243a";
const themes={
  archive:["#f6e8d0","#e8cfaa","#ad6944","#e7a951"],
  city:["#e1edfa","#bdd6eb","#497ba8","#edab52"],
  lab:["#e5f1f2","#bddad9","#367f8b","#efad5a"],
  ocean:["#d8eff4","#a9d7e5","#237998","#e5a657"],
  clinic:["#edf1e7","#cdddc9","#54836d","#df936b"],
  abstract:["#f1e7fa","#d9c4ed","#8260aa","#e4a15d"]
};

// Joint positions are in the character's local coordinate system.
const poses={
  rest:[[-31,-10,-35,25,-17,75,-22,109],[31,-10,35,25,17,75,22,109]],
  point:[[-32,-10,-36,25,-17,75,-22,109],[43,-49,76,-69,17,75,22,109]],
  explain:[[-44,-23,-63,-43,-17,75,-22,109],[44,-23,63,-43,17,75,22,109]],
  think:[[-31,-10,-35,25,-17,75,-22,109],[35,-26,23,-57,17,75,22,109]],
  surprise:[[-42,-52,-55,-74,-20,70,-26,108],[42,-52,55,-74,20,70,26,108]],
  walk:[[-38,-13,-48,13,-27,68,-46,103],[38,-13,48,13,28,74,45,108]],
  shrug:[[-44,-27,-62,-37,-17,75,-22,109],[44,-27,62,-37,17,75,22,109]]
};
const mix=(a,b,p)=>a+(b-a)*p;
const ease=p=>p*p*(3-2*p);
const clamp=x=>Math.max(0,Math.min(1,x));

const Stick = ({x,y,scale=1,flip=false,action="explain",t=0,accent="#e3a24f"}) => {
  const phase=Math.sin(t*5), blink=(t%3.4)>3.23;
  const target=poses[action] || poses.explain;
  const blend=ease(clamp(t*3));
  const base=poses.rest;
  const joints=target.map((side,i)=>side.map((v,j)=>mix(base[i][j],v,blend)));
  if (action==="walk") {
    joints[0][0]+=phase*9; joints[0][2]+=phase*17;
    joints[1][0]-=phase*9; joints[1][2]-=phase*17;
    joints[0][4]-=phase*9; joints[0][6]-=phase*20;
    joints[1][4]+=phase*9; joints[1][6]+=phase*20;
  } else if (action==="point" || action==="explain" || action==="shrug") {
    joints[1][3]+=2.5*Math.sin(t*4);
  }
  return <g transform={"translate("+x+" "+(y+2*Math.sin(t*3))+") scale("+(flip?-scale:scale)+" "+scale+")"}>
    <ellipse cx="0" cy="116" rx="48" ry="7" fill={ink} opacity=".14"/>
    <g fill="none" stroke={ink} strokeWidth="7" strokeLinecap="round" strokeLinejoin="round">
      <path d="M0 -43 L0 43"/>
      {joints.map((j,i)=><g key={i}>
        <path d={"M0 -35 L"+j[0]+" "+j[1]+" L"+j[2]+" "+j[3]}/>
        <path d={"M0 43 L"+j[4]+" "+j[5]+" L"+j[6]+" "+j[7]+" l"+(i?11:-11)+" 1"}/>
        <circle cx={j[2]} cy={j[3]} r="4.5" fill={ink} stroke="none"/>
      </g>)}
    </g>
    <path d="M-13 -38 Q0 -31 13 -38 L7 -24 -9 -25Z" fill={accent} stroke={ink} strokeWidth="3"/>
    <path d="M4 -28 Q16 -20 18 -8 L9 -11 2 -24Z" fill={accent} stroke={ink} strokeWidth="2.5"/>
    <g transform={"translate(0 -70) rotate("+(action==="think"?-12:action==="surprise"?-5:3*Math.sin(t*2))+")"}>
      <circle r="30" fill="url(#stickFace)" stroke={ink} strokeWidth="5"/>
      <path d="M-21 -16 Q-8 -30 7 -25" stroke="#fff" strokeWidth="3" opacity=".75" fill="none" strokeLinecap="round"/>
      {blink ? <path d="M-13 -2 h9 M5 -2 h9" stroke={ink} strokeWidth="3" strokeLinecap="round"/> : <>
        <ellipse cx="-9" cy="-3" rx="3.5" ry={action==="surprise"?6:4.5} fill={ink}/>
        <ellipse cx="10" cy="-3" rx="3.5" ry={action==="surprise"?6:4.5} fill={ink}/>
      </>}
      {action==="surprise" ? <ellipse cx="1" cy="13" rx="5" ry="7" fill={ink}/> :
        action==="think" ? <path d="M-4 13 l10 -2" stroke={ink} strokeWidth="3" strokeLinecap="round"/> :
        <path d="M-7 11 Q1 19 9 10" fill="none" stroke={ink} strokeWidth="3" strokeLinecap="round"/>}
    </g>
  </g>;
};

const actionFor = scene => {
  if (["walk","point","explain","think","surprise","shrug","rest"].includes(scene.action)) return scene.action;
  const s=(scene.text || "").toLowerCase();
  if (/\b(why|wonder|question|thought|think|remember)\b/.test(s)) return "think";
  if (/\b(surprise|surprising|shock|unexpected|never|suddenly)\b/.test(s)) return "surprise";
  if (/\b(walk|travel|journey|moved|escape|swim)\b/.test(s)) return "walk";
  if (["story_timeline","story_process"].includes(scene.kind)) return "point";
  if (scene.kind==="story_comparison") return "shrug";
  return "explain";
};

const Paper = ({setting,theme,t}) => {
  const [paper,shade,accent,gold]=theme;
  const interior=["archive","lab","clinic"].includes(setting);
  return <g>
    <rect width="540" height="960" fill="url(#paperPaint)"/>
    <circle cx="420" cy="145" r="92" fill={gold} opacity=".18"/>
    {Array.from({length:110},(_,i)=><circle key={i} cx={(i*97+19)%540} cy={(i*137+43)%960}
      r={.8+i%3*.38} fill={accent} opacity=".16"/>)}
    {setting==="ocean" ? <>
      {Array.from({length:6},(_,i)=><path key={i} d={"M"+(i*115-130)+" 0 l28 0 -170 590 -30 0Z"} fill="#fff" opacity=".16"/>)}
      {Array.from({length:22},(_,i)=><circle key={i} cx={(i*73)%540} cy={((i*71-t*(4+i%3))%660+660)%660}
        r={2+i%4} fill="none" stroke={accent} strokeWidth="2" opacity=".4"/>)}
      <path d="M0 690 Q90 645 220 693 T540 663 V960 H0Z" fill={shade}/>
      {Array.from({length:10},(_,i)=><path key={i} d={"M"+(i*59)+" 760 q-18 -35 0 -69 q14 -18 3 -36"} stroke={accent} strokeWidth="5" fill="none" opacity=".5"/>)}
    </> : <>
      {interior ? <g stroke={accent} strokeWidth="3" opacity=".22" fill="none">
        <rect x="26" y="95" width="172" height="200" rx="8"/>
        <path d="M112 95 V295 M26 192 H198"/>
        <rect x="324" y="112" width="184" height="151" rx="8"/>
        <path d={setting==="archive"?"M338 233 H493 M338 197 H493 M338 159 H493":"M339 223 Q373 153 405 205 T493 150"}/>
      </g> : setting==="city" ? <g opacity=".24" fill={accent}>
        {Array.from({length:10},(_,i)=><rect key={i} x={i*58-20} y={380-(80+i*37%110)} width="48" height={80+i*37%110} rx="3"/>)}
      </g> : <g opacity=".2" stroke={accent} strokeWidth="3" fill="none">
        <circle cx="105" cy="180" r="65"/><circle cx="105" cy="180" r="42"/>
        <path d="M340 102 l90 42 -40 74 -72 -37Z"/>
      </g>}
      <path d="M0 690 Q145 672 270 690 T540 684 V960 H0Z" fill={shade}/>
      <path d="M0 690 Q145 672 270 690 T540 684" stroke={accent} opacity=".34" strokeWidth="3" fill="none"/>
    </>}
  </g>;
};

export const StickmanScene = ({scene,frame,caption,activeWord}) => {
  const t=frame/30, p=clamp(frame/Math.max(1,scene.frames-1));
  const setting=themes[scene.setting]?scene.setting:"abstract", theme=themes[setting];
  const [paper,shade,accent,gold]=theme;
  const action=actionFor(scene);
  const compare=scene.kind==="story_comparison";
  const detail=scene.shot==="detail", close=scene.shot==="close";
  const size=close?1.65:detail?1.04:1.3;
  const x=compare?145:detail?120:close?190:150;
  const y=close?570:detail?650:600;
  const propX=compare?393:detail?330:370, propY=detail?350:360;
  const propSize=detail?1.5:1.06;
  const creature=["fish","octopus","jellyfish"].includes(scene.prop);
  const labels=scene.labels || [];
  const showSteps=["story_timeline","story_process"].includes(scene.kind) && labels.length>1;
  return <svg viewBox="0 0 540 960" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <linearGradient id="paperPaint" x1="0" y1="0" x2=".8" y2="1"><stop stopColor={paper}/><stop offset="1" stopColor={shade}/></linearGradient>
      <linearGradient id="stickFace" x1="0" y1="0" x2="1" y2="1"><stop stopColor="#fffef2"/><stop offset=".48" stopColor="#fff2ce"/><stop offset="1" stopColor={gold}/></linearGradient>
    </defs>
    <g transform={"translate(270 480) scale("+(1+.035*p)+") translate(-270 -480)"}>
      <Paper setting={setting} theme={theme} t={t}/>
      {scene.imageData && <image href={scene.imageData} x="0" y="0" width="540" height="960" preserveAspectRatio="xMidYMid slice" opacity=".8"/>}
      {showSteps && <g>
        {labels.slice(0,4).map((label,i)=>{
          const n=Math.min(4,labels.length), w=440/n, cx=50+w*(i+.5), selected=i===Math.min(n-1,Math.floor(p*n));
          return <g key={i}>
            <circle cx={cx} cy="130" r={selected?20:15} fill={selected?gold:paper} stroke={accent} strokeWidth="3"/>
            <FittedText x={cx} y="170" textAnchor="middle" size={17} width={w-8} fill={ink} fontFamily="DejaVu Sans, sans-serif" fontWeight="bold">{label}</FittedText>
          </g>;
        })}
      </g>}
      {compare ? <>
        <Stick x={145} y={y} scale={1.17} action="shrug" t={t} accent={gold}/>
        <Stick x={390} y={y} scale={1.17} flip action="think" t={t+.5} accent={accent}/>
        {labels.slice(0,2).map((l,i)=><FittedText key={i} x={i?390:145} y="370" textAnchor="middle" size={22}
          width={190} fill={ink} fontFamily="DejaVu Sans, sans-serif" fontWeight="bold">{l}</FittedText>)}
      </> : <>
        <g transform={"translate("+propX+" "+(propY+4*Math.sin(t*2))+") scale("+propSize+")"}>
          {creature ? <g transform="translate(-270 -410)"><Creature type={scene.prop} t={t} accent={accent} mid={shade}/></g> :
            <Prop name={scene.prop} accent={accent} dark={ink} light={paper} t={t}/>}
        </g>
        <Stick x={x+(action==="walk"?p*50:0)} y={y} scale={size} action={action} t={t+.1} accent={gold}/>
      </>}
    </g>
    <GlossCaption scene={scene} frame={frame} caption={caption} activeWord={activeWord}/>
  </svg>;
};
