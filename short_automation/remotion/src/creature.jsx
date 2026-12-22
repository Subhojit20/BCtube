import React from "react";

export const Creature = ({type, t, accent, mid}) => {
  const bob = 9 * Math.sin(t * 1.8);
  return <g transform={"translate(270 "+(410+bob)+") scale("+(1+.025*Math.sin(t*2))+")"}>
    {type === "jellyfish" ? <>
      {Array.from({length:8},(_,i)=>{const x=-105+i*30;return <path key={i} d={"M"+x+" 15 Q"+(x+35*Math.sin(t+i))+" 100 "+(x-18)+" 185 T"+(x+5)+" 228"} fill="none" stroke={accent} strokeWidth={3+i%3} opacity=".65"/>})}
      <path d="M-140 20 C-136 -120 -65 -155 0 -155 C80 -155 145 -88 140 20 Q100 52 65 20 Q30 55 0 20 Q-32 55 -65 20 Q-100 50 -140 20Z" fill={mid} stroke={accent} strokeWidth="4"/>
      {Array.from({length:9},(_,i)=><path key={i} d={"M"+(-108+i*27)+" 8 Q"+(-90+i*22)+" -70 0 -145"} stroke={accent} opacity=".45" fill="none" strokeWidth="2"/>)}
    </> : type === "octopus" ? <>
      {Array.from({length:8},(_,i)=>{const x=-85+i*24;return <path key={i} d={"M"+x+" 5 Q"+(x*1.8)+" 105 "+(x*1.5+25*Math.sin(t+i))+" 165 Q"+(x*1.3)+" 195 "+(x*1.1)+" 145"} fill="none" stroke={accent} strokeWidth="10" strokeLinecap="round" opacity=".75"/>})}
      <path d="M-85 15 C-125 -60 -75 -150 0 -150 C85 -150 115 -60 85 15 Q0 80 -85 15Z" fill={mid} stroke={accent} strokeWidth="4"/>
      {[-40,40].map(x=><g key={x}><circle cx={x} cy="-15" r="16" fill={accent}/><circle cx={x} cy="-15" r="7" fill="#071321"/></g>)}
    </> : <>
      <path d="M-105 0 L-175 -75 Q-150 0 -175 75Z" fill={mid} stroke={accent} strokeWidth="4"/>
      <path d="M-115 0 Q-60 -110 35 -100 Q125 -90 155 -10 Q132 70 30 86 Q-65 95 -115 0Z" fill={mid} stroke={accent} strokeWidth="4"/>
      <path d="M-30 -95 Q-5 -155 50 -115 L65 -93 M-15 78 Q5 132 55 83" fill={mid} stroke={accent} strokeWidth="4"/>
      <path d="M83 -83 Q85 -150 125 -144" fill="none" stroke={accent} strokeWidth="4"/>
      <circle cx="125" cy="-144" r="15" fill={accent} opacity=".2"/><circle cx="125" cy="-144" r="7" fill={accent}/>
      <circle cx="104" cy="-40" r="13" fill={accent}/><circle cx="108" cy="-40" r="6" fill="#071321"/>
      <path d="M115 20 Q137 28 150 9 M-35 0 Q8 -45 42 3 Q4 50 -35 0Z" fill="none" stroke={accent} strokeWidth="3"/>
    </>}
  </g>;
};
