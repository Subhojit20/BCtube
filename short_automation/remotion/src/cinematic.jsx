import {GlossCaption} from "./gloss-caption";
import {Creature as CreatureForStory} from "./creature";
import React from "react";

// Original, frame-driven illustrations for full-screen educational scenes.
const palettes = {
  archive: ["#6e9cbb","#f3c68d","#554966","#a77a61","#ffd99a"],
  city: ["#5a97d3","#f5bb94","#445875","#8296ac","#ffdc9c"],
  lab: ["#4b83a5","#a5d5d6","#31465e","#6b99a4","#f7d083"],
  ocean: ["#12658b","#123b68","#09243f","#176479","#79f5db"],
  clinic: ["#80b6ba","#e7d8bc","#456777","#9ab6b2","#ffc992"],
  abstract: ["#7566a5","#edaa9c","#3d3a6d","#8877ad","#ffe2a2"]
};

const Set = ({setting, t, palette}) => {
  const [sky, light, dark, wall, accent] = palette;
  const ocean = setting === "ocean", interior = ["archive","lab","clinic"].includes(setting);
  return <g>
    <rect width="540" height="960" fill="url(#skyPaint)"/>
    <circle cx="405" cy="150" r="105" fill={accent} opacity=".16"/>
    {Array.from({length:13},(_,i)=><ellipse key={i} cx={(i*103+t*(ocean?3:1))%660-60}
      cy={48+(i*53)%205} rx={26+(i%4)*16} ry={6+(i%3)*4} fill={light} opacity={ocean ? .09 : .22}/>)}
    {ocean ? <>
      {Array.from({length:9},(_,i)=><path key={i} d={"M"+(i*95-180)+" 0 l85 0 -230 570 -90 0Z"} fill="#b5fff0" opacity={.025+i%3*.018}/>)}
      <path d="M0 670 Q100 590 210 655 T540 615 V960 H0Z" fill={wall}/>
      <path d="M0 735 Q140 640 300 720 T540 682 V960 H0Z" fill={dark}/>
      {Array.from({length:16},(_,i)=>{const x=i*40-25,y=720+(i%3)*30;return <g key={i} stroke={i%2?accent:"#c986a9"} strokeWidth="5" fill="none" opacity=".7">
        <path d={"M"+x+" 850 Q"+(x-20)+" "+y+" "+(x+8*Math.sin(t+i))+" "+(y-36)}/>
        <path d={"M"+x+" 790 q-24 -25 -28 -48 M"+x+" 807 q24 -30 28 -55"}/></g>})}
      {Array.from({length:35},(_,i)=><circle key={i} cx={(i*71)%540} cy={((i*89-t*(5+i%5))%900+900)%900} r={1+i%3} fill={accent} opacity=".45"/>)}
    </> : interior ? <>
      <rect x="0" y="220" width="540" height="500" fill={wall}/>
      <path d="M0 220 L270 150 L540 220 V245 L270 180 L0 245Z" fill={dark}/>
      <rect x="28" y="255" width="190" height="245" rx="8" fill={dark}/>
      <rect x="39" y="266" width="168" height="222" rx="4" fill="url(#skyPaint)"/>
      <path d="M39 422 Q90 365 145 405 T207 387 V488 H39Z" fill={sky} opacity=".7"/>
      <path d="M123 266 V488 M39 374 H207" stroke={dark} strokeWidth="8"/>
      {setting==="archive" ? <g>
        <rect x="290" y="248" width="226" height="367" rx="8" fill={dark}/>
        {[0,1,2].map(row=><g key={row}>{Array.from({length:8},(_,i)=><rect key={i} x={300+i*25} y={270+row*105+(i%3)*6} width={18+i%3} height={70-i%3*6} rx="3" fill={[accent,sky,light,wall][(i+row)%4]}/>)}
          <rect x="294" y={351+row*105} width="218" height="10" fill={wall}/></g>)}
      </g> : <g>
        <rect x="280" y="260" width="230" height="205" rx="12" fill={dark}/>
        <rect x="291" y="272" width="208" height="180" rx="6" fill={sky}/>
        <path d={setting==="clinic"?"M300 370 H340 l15 -40 20 78 20 -52 15 14 H485":"M305 414 Q350 300 390 375 T485 309"} stroke={accent} strokeWidth="5" fill="none"/>
        <rect x="275" y="510" width="250" height="90" rx="10" fill={dark}/>
        {[0,1,2,3].map(i=><circle key={i} cx={310+i*55} cy="540" r="10" fill={i%2?accent:wall}/>)}
      </g>}
      <path d="M0 665 L270 610 L540 665 V960 H0Z" fill={dark}/>
      {Array.from({length:7},(_,i)=><path key={i} d={"M270 610 L"+(i*120-90)+" 960"} stroke={wall} opacity=".42" strokeWidth="3"/>)}
    </> : setting==="city" ? <>
      {Array.from({length:11},(_,i)=>{const x=i*58-30,h=90+(i*47)%180;return <g key={i}>
        <rect x={x} y={620-h} width="54" height={h} fill={i%2?wall:dark}/>
        {Array.from({length:8},(_,j)=><rect key={j} x={x+8+(j%2)*23} y={630-h+Math.floor(j/2)*30} width="12" height="15" fill={accent} opacity=".6"/>)}
      </g>})}
      <path d="M0 620 H540 V960 H0Z" fill={dark}/>
      <path d="M235 620 H305 L510 960 H30Z" fill={wall}/>
      <path d="M270 630 V960" stroke={accent} strokeWidth="5" strokeDasharray="20 22" opacity=".7"/>
    </> : <>
      {Array.from({length:12},(_,i)=><circle key={i} cx={(i*83)%560} cy={190+(i*67)%490} r={20+i%4*15} fill={i%2?light:wall} opacity=".25"/>)}
      <path d="M0 720 Q160 605 310 700 T540 660 V960 H0Z" fill={dark}/>
    </>}
    {Array.from({length:110},(_,i)=><circle key={i} cx={(i*97+31)%540} cy={(i*173+19)%960} r={.7+i%3*.35} fill={i%2?light:dark} opacity=".13"/>)}
    <rect width="540" height="960" fill="url(#vignette)"/>
  </g>;
};

export const Prop = ({name, accent, dark, light, t}) => {
  if (["fish","octopus","jellyfish"].includes(name)) return null;
  switch(name) {
    case "airplane": return <g transform={"rotate("+(-12+3*Math.sin(t))+")"} fill="#e5e6df" stroke={dark} strokeWidth="4" strokeLinejoin="round">
      <path d="M-108 9 L-45 -5 0 -80 22 -82 7 -7 80 -6 112 6 80 19 7 22 22 78 0 78 -43 26 -107 24 -128 -6 -109 -7Z"/>
      <path d="M70 -5 Q89 -4 101 5 L72 8Z" fill="#668eaa"/>
      {[0,1,2,3].map(i=><circle key={i} cx={24+i*12} cy="5" r="3" fill={dark}/>)}
    </g>;
    case "brain": return <g fill="#d893a1" stroke="#764d71" strokeWidth="4">
      <path d="M-87 8 C-113 -24 -91 -60 -64 -63 C-50 -93 -18 -94 2 -77 C31 -96 68 -79 73 -57 C102 -42 104 -8 85 13 C98 46 64 70 32 62 L12 84 -2 63 C-43 79 -82 55 -87 8Z"/>
      {["M-66 -48 Q-39 -43 -47 -18 T-28 15","M-24 -71 Q-7 -43 -22 -24 T-10 15","M12 -66 Q35 -45 14 -24 T23 12","M55 -55 Q36 -28 55 -7 T47 30","M-70 13 Q-43 8 -38 40","M-20 39 Q3 22 22 44"].map(d=><path key={d} d={d} fill="none" strokeLinecap="round"/>)}
    </g>;
    case "heart": return <path d="M0 72 C-30 43 -102 1 -81 -49 C-60 -87 -19 -77 0 -47 C22 -78 67 -84 85 -46 C105 2 40 45 0 72Z" fill="#d96675" stroke="#813e59" strokeWidth="5"/>;
    case "book": return <g stroke={dark} strokeWidth="4" strokeLinejoin="round">
      <path d="M-100 -48 Q-42 -72 0 -38 Q46 -72 100 -48 V55 Q48 38 0 68 Q-45 38 -100 55Z" fill={light}/>
      <path d="M0 -38 V68 M-82 -27 Q-40 -42 -15 -23 M-82 -4 Q-40 -19 -15 0 M17 -23 Q52 -42 82 -27 M17 0 Q52 -19 82 -4" fill="none"/>
    </g>;
    case "chart": return <g>
      <rect x="-100" y="-72" width="200" height="144" rx="10" fill={light} stroke={dark} strokeWidth="5"/>
      <path d="M-75 43 H75 M-75 43 V-45" fill="none" stroke={dark} strokeWidth="4"/>
      {[32,52,72].map((h,i)=><rect key={i} x={-56+i*42} y={43-h} width="25" height={h} rx="4" fill={i%2?accent:"#688fa7"}/>)}
    </g>;
    case "clock": return <g stroke={dark} strokeWidth="5"><circle r="70" fill={light}/>
      <path d={"M0 0 L"+(35*Math.sin(t*.2))+" -44 M0 0 L32 18"} fill="none" strokeLinecap="round"/>
      <circle r="5" fill={dark}/></g>;
    case "building": return <g stroke={dark} strokeWidth="4"><path d="M-90 -32 L0 -80 90 -32Z" fill={accent}/>
      <rect x="-80" y="-30" width="160" height="90" fill={light}/>
      {[-55,-18,18,55].map(x=><rect key={x} x={x-8} y="-20" width="16" height="69" fill={accent}/>)}
      <path d="M-90 60 H90 V73 H-90Z" fill={wallColor(light)}/></g>;
    case "network": return <g stroke={accent} strokeWidth="4">
      {Array.from({length:6},(_,i)=>{const x=65*Math.cos(i*Math.PI/3+t*.15),y=65*Math.sin(i*Math.PI/3+t*.15);return <g key={i}><path d={"M0 0 L"+x+" "+y}/><circle cx={x} cy={y} r="13" fill={light}/></g>})}
      <circle r="21" fill={accent}/></g>;
    default: return <g><circle r="65" fill={accent} opacity=".3"/><path d="M0 -55 L55 -20 40 46 -40 46 -55 -20Z" fill={light} stroke={dark} strokeWidth="5"/></g>;
  }
};
const wallColor = x => x;

const ease = x => {
  const v = Math.max(0, Math.min(1, x));
  return v * v * (3 - 2 * v);
};

const Guide = ({t, palette, speaking, action = "", progress = 0}) => {
  const [,,dark,wall,accent] = palette;
  const phase = t * 5;
  const walking = action === "walk";
  const pointing = action === "point" || action === "explain";
  const thinking = action === "think";
  const surprised = action === "surprise";
  const shrug = action === "shrug";
  const gesture = ease(progress * 3) * (1 - .25 * ease((progress - .75) * 4));
  const blink = (t % 3.7) > 3.52 && !surprised;
  const step = walking ? Math.sin(phase) : 0;
  const rightX = pointing ? 62 + 42 * gesture : thinking ? 35 : shrug ? 75 : 62;
  const rightY = pointing ? 80 - 55 * gesture : thinking ? 12 : shrug ? 34 : 98 + step * 16;
  const leftY = shrug ? 34 : 104 - step * 16;
  const headTilt = thinking ? -10 : surprised ? -5 : 3 * Math.sin(t * 1.8);
  return <g stroke={dark} strokeLinecap="round" strokeLinejoin="round">
    <g fill="none" strokeWidth="9">
      <path d={"M-28 118 L"+(-37+step*22)+" 173 "+(-58+step*30)+" 182"}/>
      <path d={"M28 118 L"+(37-step*22)+" 173 "+(57-step*30)+" 181"}/>
      <path d={"M-43 45 Q-75 65 -82 "+leftY}/>
      <path d={"M42 48 Q75 "+(shrug?20:55)+" "+rightX+" "+rightY}/>
    </g>
    <circle cx="-82" cy={leftY} r="10" fill="#f5c49f" strokeWidth="3"/>
    <circle cx={rightX} cy={rightY} r="11" fill="#f5c49f" strokeWidth="3"/>
    {pointing && <path d={"M"+rightX+" "+rightY+" l18 -4"} stroke="#f5c49f" strokeWidth="7"/>}
    <path d="M-44 38 Q0 18 44 38 L52 112 Q0 136 -52 112Z" fill="url(#coatPaint)" strokeWidth="5"/>
    <path d="M-38 40 Q0 56 38 40 L30 57 Q0 68 -30 56Z" fill={accent} strokeWidth="3"/>
    <path d="M0 64 V116" stroke="#d4e6d6" strokeWidth="3"/>
    <circle cx="-25" cy="82" r="8" fill={accent} strokeWidth="2"/>
    <g transform={"rotate("+headTilt+" 0 30)"}>
      <ellipse cx="0" cy="-12" rx="64" ry="67" fill="url(#facePaint)" strokeWidth="5"/>
      <path d="M-62 -20 Q-65 -85 -8 -82 Q12 -100 28 -80 Q70 -72 63 -25 Q48 -51 29 -54 Q5 -40 -20 -55 Q-42 -47 -62 -20Z" fill="#47374a" strokeWidth="5"/>
      {blink ? <path d="M-32 -13 h19 M14 -13 h19" strokeWidth="4"/> : <>
        {[-23,23].map(x=><g key={x}><ellipse cx={x} cy="-14" rx="13" ry={surprised?21:17} fill="#fff8e8" strokeWidth="3"/>
          <circle cx={x+(pointing?5:thinking?-3:3)} cy={thinking?-19:-12} r="6" fill={dark} stroke="none"/></g>)}
      </>}
      {surprised ? <ellipse cx="0" cy="22" rx="9" ry="12" fill={dark} stroke="none"/> :
        speaking ? <ellipse cx="0" cy="19" rx="10" ry={4+4*Math.abs(Math.sin(t*12))} fill={dark} stroke="none"/> :
        <path d="M-11 17 Q0 27 11 17" fill="none" strokeWidth="3"/>}
    </g>
  </g>;
};

export const CinematicScene = ({scene, frame, caption, activeWord}) => {
  const t=frame/30, p=Math.min(1,frame/Math.max(1,scene.frames-1));
  const setting=palettes[scene.setting] ? scene.setting : "abstract";
  const palette=palettes[setting], [sky,light,dark,wall,accent]=palette;
  const shot=scene.shot || "wide";
  const guideScale=shot==="close"?1.7:shot==="detail" ? .8 : 1.18;
  const guideX=shot==="close"?180:shot==="detail"?95:120;
  const guideY=shot==="close"?610:shot==="detail"?696:620;
  const propScale=shot==="detail"?1.65:shot==="close"?1.05:1.22;
  const propX=shot==="detail"?290:345, propY=shot==="detail"?390:355;
  const creatureType = ["fish","octopus","jellyfish"].includes(scene.prop) ? scene.prop :
    scene.kind === "story_creature" ? (scene.creatureType || "fish") : null;
  const creature = Boolean(creatureType);
  const action = scene.action || (shot === "detail" ? "rest" : "explain");
  const motion = ease(p);
  const cameraScale = shot === "detail" ? 1.025 + .035 * motion :
    shot === "close" ? 1.015 + .025 * motion : 1 + .035 * motion;
  const cameraX = shot === "detail" ? -4 * motion : shot === "close" ? 3 * motion : 0;
  const guideTravel = action === "walk" ? 22 * (motion - .5) : 0;
  const guidePosition = guideX + guideTravel;
  const reveal = ease((p - .04) / .52);
  const propMotion = action === "surprise" ? 7 * Math.sin(Math.PI * reveal) :
    action === "point" || action === "explain" ? 3 * Math.sin(Math.PI * reveal) : 0;
  return <svg viewBox="0 0 540 960" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <linearGradient id="skyPaint" x1="0" y1="0" x2=".3" y2="1"><stop stopColor={sky}/><stop offset="1" stopColor={light}/></linearGradient>
      <radialGradient id="vignette"><stop offset=".55" stopColor={dark} stopOpacity="0"/><stop offset="1" stopColor={dark} stopOpacity=".4"/></radialGradient>
      <linearGradient id="facePaint" x1="0" y1="0" x2=".8" y2="1"><stop stopColor="#ffe1b8"/><stop offset="1" stopColor="#db987e"/></linearGradient>
      <linearGradient id="coatPaint" x1="0" y1="0" x2="1" y2="1"><stop stopColor="#5ab2a7"/><stop offset="1" stopColor="#246779"/></linearGradient>
      <linearGradient id="colorSheen" x1="0" y1="0" x2="1" y2="1">
        <stop stopColor="#fff5ce" stopOpacity="0"/><stop offset=".38" stopColor="#fff5ce" stopOpacity=".08"/>
        <stop offset=".54" stopColor="#ffffff" stopOpacity=".025"/><stop offset="1" stopColor="#263d88" stopOpacity=".08"/>
      </linearGradient>
      <linearGradient id="captionShade" x1="0" y1="0" x2="0" y2="1"><stop stopColor={dark} stopOpacity="0"/><stop offset="1" stopColor="#10182b" stopOpacity=".45"/></linearGradient>
    </defs>
    <g transform={"translate("+(270+cameraX)+" 480) scale("+cameraScale+") translate(-270 -480)"}>
      <Set setting={setting} t={t+scene.index*2} palette={palette}/>
      {scene.imageData && <image href={scene.imageData} x="-12" y="-20" width="564" height="1000" preserveAspectRatio="xMidYMid slice"/>}
      <g transform={"translate("+propX+" "+(propY+5*Math.sin(t*2)-propMotion)+") scale("+propScale+")"}>
        {creature ? <g transform="translate(-270 -410)"><CreatureForStory type={creatureType} t={t} accent={accent} mid={wall}/></g> :
          <Prop name={scene.prop} accent={accent} dark={dark} light={light} t={t}/>}
      </g>
      <ellipse cx={guidePosition} cy={guideY+180*guideScale} rx={65*guideScale} ry={13*guideScale} fill={dark} opacity=".3"/>
      <g transform={"translate("+guidePosition+" "+(guideY+4*Math.sin(t*3))+") scale("+guideScale+")"}>
        <Guide t={t+scene.index} palette={palette} speaking={shot!=="detail"} action={action} progress={p}/>
      </g>
    </g>
    <rect width="540" height="960" fill="url(#colorSheen)" pointerEvents="none"/>
    <GlossCaption scene={scene} frame={frame} caption={caption} activeWord={activeWord}/>

  </svg>;
};
