import React from "react";
import {GlossCaption, FittedText} from "./gloss-caption";

// Normalized camera keyframes are evaluated for every output frame.
const cameraAt = (keys, progress) => {
  const fallback = {zoom: 1, x: 0, y: 0};
  if (!Array.isArray(keys) || keys.length < 2) return fallback;
  const p = Math.max(0, Math.min(1, progress));
  const end = keys.findIndex(k => k.at >= p);
  if (end <= 0) return end === 0 ? keys[0] : keys[keys.length - 1];
  const a = keys[end - 1], b = keys[end];
  const t = Math.max(0, Math.min(1, (p - a.at) / Math.max(.0001, b.at - a.at)));
  return {zoom: a.zoom + (b.zoom - a.zoom) * t,
          x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t};
};

export const IllustratedScene = ({scene, frame, caption, activeWord}) => {
  const progress = frame / Math.max(1, scene.frames - 1);
  const camera = cameraAt(scene.visualPlan?.keyframes, progress);
  return <svg viewBox="0 0 540 960" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <linearGradient id="illustrationBg" x1="0" y1="0" x2="1" y2="1">
        <stop stopColor="#101b2c"/><stop offset="1" stopColor="#263b51"/>
      </linearGradient>
      <clipPath id="illustrationWindow"><rect x="20" y="160" width="500" height="510" rx="12"/></clipPath>
    </defs>
    <rect width="540" height="960" fill="url(#illustrationBg)"/>
    <image href={scene.imageData} x="0" y="0" width="540" height="960"
      preserveAspectRatio="xMidYMid slice" opacity=".16"/>
    <FittedText x="30" y="88" size={28} width={465} fontFamily="DejaVu Sans, sans-serif"
      fontWeight="bold" fill="#ffffff">{scene.headline || scene.topic}</FittedText>
    <g clipPath="url(#illustrationWindow)">
      <rect x="20" y="160" width="500" height="510" fill="#243349"/>
      <g transform={`translate(${270 + camera.x} ${415 + camera.y}) scale(${camera.zoom}) translate(-270 -415)`}>
        <image href={scene.imageData} x="20" y="160" width="500" height="510"
          preserveAspectRatio="xMidYMid meet"/>
      </g>
    </g>
    <GlossCaption scene={scene} frame={frame} caption={caption} activeWord={activeWord}/>
  </svg>;
};
