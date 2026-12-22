import {StickmanScene} from "./stickman";
import {GlossCaption} from "./gloss-caption";
import {CinematicScene} from "./cinematic";
import {StoryScene} from "./story";
import {IllustratedScene} from "./illustrated";
import React from "react";
import {AbsoluteFill, Composition, registerRoot, useCurrentFrame} from "remotion";

const captionAt = (scene, seconds) => {
  const words = scene.words || [];
  if (words.length) {
    let current = 0;
    words.forEach((w, i) => { if (w.start <= seconds) current = i; });
    const start = Math.floor(current / 4) * 4;
    return [words.slice(start, start + 4).map(w => w.word.trim()), current - start];
  }
  const tokens = (scene.text || "").split(/\s+/).filter(Boolean);
  const current = Math.min(tokens.length - 1,
    Math.max(0, Math.floor(seconds * 30 / scene.frames * tokens.length)));
  const start = Math.floor(Math.max(0, current) / 4) * 4;
  return [tokens.slice(start, start + 4), current - start];
};

const Scene = ({scene, frame}) => {
  const seconds = frame / 30;
  const progress = Math.min(1, frame / Math.max(1, scene.frames - 1));
  const [caption, activeWord] = captionAt(scene, seconds);
  if (scene.imageData && scene.visualPlan) return <IllustratedScene scene={scene} frame={frame} caption={caption} activeWord={activeWord}/>;
  if (scene.kind?.startsWith("story_") && scene.visualStyle === "stickman") return <StickmanScene scene={scene} frame={frame} caption={caption} activeWord={activeWord}/>;
  if (scene.kind?.startsWith("story_") && scene.visualStyle !== "diagram") return <CinematicScene scene={scene} frame={frame} caption={caption} activeWord={activeWord}/>;
  if (scene.kind?.startsWith("story_")) return <StoryScene scene={scene} frame={frame} caption={caption} activeWord={activeWord}/>;
  const fade = Math.min(1, frame / 5, (scene.frames - 1 - frame) / 5);
  const font = "DejaVu Sans, sans-serif";
  return <svg viewBox="0 0 540 960" width="100%" height="100%">
    <defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stopColor="#0a1223"/><stop offset="100%" stopColor="#17243c"/>
    </linearGradient></defs>
    <rect width="540" height="960" fill="url(#bg)"/>
    <g fontFamily={font} fontWeight="bold">
      <text x="32" y="65" fontSize="20" fill="#66d9ff">FIELD NOTES</text>
      <text x="508" y="65" textAnchor="end" fontSize="20" fill="#87a7c4">
        {String(scene.index + 1).padStart(2, "0")}</text>
      <path d="M32 90 H508" stroke="#28435d" strokeWidth="2"/>
      {scene.kind === "code" ? <>
        <text x="270" y="150" textAnchor="middle" fontSize="24" fill="#66d9ff">CODE EXAMPLE</text>
        <rect x="25" y="190" width="490" height="460" rx="18" fill="#101f32" stroke="#386687" strokeWidth="2"/>
        {["#ff766d", "#f8c65d", "#50d7ab"].map((c, i) =>
          <circle key={c} cx={50 + i * 20} cy="215" r="5" fill={c}/>)}
        {scene.code.split("\n").map((line, i, all) => {
          const available = Math.floor(all.join("").length * Math.min(1, progress * 1.8));
          const before = all.slice(0, i).join("").length;
          return <text key={i} x="43" y={285 + 45 * i} fill="#8be9c4"
            fontFamily="DejaVu Sans Mono, monospace" fontSize={Math.min(18, 450 / Math.max(1, line.length) * 1.6)}>
            {line.slice(0, Math.max(0, available - before))}</text>;
        })}
      </> : scene.kind === "flow" ? <>
        <text x="270" y="150" textAnchor="middle" fontSize="24" fill="#66d9ff">TOOL MAP</text>
        {scene.cards.map((card, i) => {
          const gap = Math.min(116, 440 / Math.max(1, scene.cards.length));
          const y = 192 + i * gap + 5 * Math.sin(seconds * 2 + i);
          const active = i === scene.active;
          return <g key={card.label}>
            <rect x="48" y={y} width="444" height="76" rx="16"
              fill={active ? "#214466" : "#172b42"} stroke={active ? "#65e5cd" : "#39759d"} strokeWidth="3"/>
            <text x="270" y={y + 32} textAnchor="middle" fontSize={card.label.length > 16 ? 20 : 24} fill="white">{card.label}</text>
            <text x="270" y={y + 60} textAnchor="middle" fontSize="16" fill="#8ddfff">{card.role}</text>
            {i < scene.cards.length - 1 && <circle cx="270" cy={y + 80 + ((seconds * .8) % 1) * (gap - 83)}
              r="6" fill="#65e5cd"/>}
          </g>;
        })}
      </> : <>
        <text x="270" y="150" textAnchor="middle" fontSize="24" fill="#66d9ff">KEY IDEA</text>
        {Array.from({length: 7}, (_, i) => {
          const h = 55 + 35 * Math.sin(seconds * 2 + i * .7);
          return <rect key={i} x={70 + i * 57} y={420 - h} width="28" height={2 * h} rx="12" fill="#39b9e8"/>;
        })}
      </>}
      <GlossCaption scene={scene} frame={frame} caption={caption} activeWord={activeWord}/>

      <rect x="30" y="880" width="480" height="6" fill="#29435d"/>
      <rect x="30" y="880" width={480 * progress} height="6" fill="#65e5cd"/>
    </g>
    <rect width="540" height="960" fill="#0a1223" opacity={0.16 * (1 - Math.max(0, fade))}/>
  </svg>;
};

const AutoTube = ({scenes}) => {
  const frame = useCurrentFrame();
  let offset = 0;
  let scene = scenes[scenes.length - 1];
  for (const candidate of scenes) {
    scene = candidate;
    if (frame < offset + candidate.frames) break;
    offset += candidate.frames;
  }
  return <AbsoluteFill><Scene scene={scene} frame={Math.max(0, frame - offset)}/></AbsoluteFill>;
};

const Root = () => <Composition id="AutoTube" component={AutoTube}
  width={1080} height={1920} fps={30} durationInFrames={30}
  defaultProps={{scenes: [{index: 0, frames: 30, text: "Preview", kind: "idea", words: []}]}}
  calculateMetadata={({props}) => ({durationInFrames: props.scenes.reduce((sum, s) => sum + s.frames, 0)})}/>;

registerRoot(Root);
