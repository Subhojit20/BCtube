import React from "react";

const themes = [
  ["#fff4c5","#ffc858","#f28b36"],
  ["#dcffff","#63e9ef","#28a5db"],
  ["#f7e4ff","#d49aff","#9769f2"],
  ["#e0ffe8","#8ce9ad","#40b99b"]
];

// Conservative glyph widths in em units. SVG textLength keeps each word in its allocated space.
export const measure = (s, size) => Array.from(String(s)).reduce((sum,c) => {
  if ("ilI1.,:;!'|".includes(c)) return sum+.32;
  if ("MW@%&QO".includes(c)) return sum+.91;
  if (/[A-Z0-9]/.test(c)) return sum+.69;
  if (c===" ") return sum+.32;
  if (/[^\u0000-\u007f]/.test(c)) return sum+.82;
  return sum+.57;
},0)*size;

export const FittedText = ({children, width, size, ...props}) => {
  const value=String(children ?? "");
  return <text {...props} fontSize={size}
    {...(measure(value,size)>width ? {textLength:width,lengthAdjust:"spacingAndGlyphs"} : {})}>{value}</text>;
};

// Keep captions in one consistent position. The scene supplies timed word groups.
const wrap = (words, size, maxWidth) => {
  const lines = [[]];
  let used = 0;
  words.forEach((word, index) => {
    const width = Math.min(maxWidth, measure(word, size));
    let gap = lines[lines.length - 1].length ? size * .32 : 0;
    if (used + gap + width > maxWidth && lines[lines.length - 1].length) {
      lines.push([]);
      used = 0;
      gap = 0;
    }
    lines[lines.length - 1].push({word, index, width, gap});
    used += gap + width;
  });
  return lines;
};

export const GlossCaption = ({scene, frame, caption, activeWord}) => {
  const words = (caption || []).map(w => String(w).trim()).filter(Boolean);
  if (!words.length) return null;
  const maxWidth = 420;
  const longest = Math.max(...words.map(w => measure(w, 1)));
  let size = Math.min(38, maxWidth / Math.max(1, longest));
  let lines = wrap(words, size, maxWidth);
  while (lines.length > 2 && size > 24) {
    size -= 1;
    lines = wrap(words, size, maxWidth);
  }
  const lineHeight = size * 1.18;
  const centerX = 252;
  const centerY = 745;
  return <g fontFamily="DejaVu Sans, sans-serif" fontWeight="bold" pointerEvents="none">
    {lines.map((line, li) => {
      const width = line.reduce((sum, w) => sum + w.width + w.gap, 0);
      let x = centerX - width / 2;
      const y = centerY + (li - (lines.length - 1) / 2) * lineHeight + size * .34;
      return <g key={li}>{line.map(({word, index, width: w, gap}) => {
        x += gap;
        const wordX = x;
        x += w;
        const attrs = {x: wordX, y, fontSize: size, textLength: w, lengthAdjust: "spacingAndGlyphs"};
        return <g key={index}>
          <text {...attrs} y={y+2} fill="#101522" stroke="#101522" strokeWidth="5.5"
            strokeLinejoin="round" opacity=".8">{word}</text>
          <text {...attrs} fill={index === activeWord ? "#ffda66" : "#ffffff"}
            stroke="#151923" strokeWidth="3" strokeLinejoin="round" paintOrder="stroke fill">{word}</text>
        </g>;
      })}</g>;
    })}
  </g>;
};
