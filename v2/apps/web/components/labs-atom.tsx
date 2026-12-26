import { useId } from "react";

export function LabsAtom({ compact = false }: { compact?: boolean }) {
  const id = useId().replace(/:/g, "");
  const metal = `url(#${id}-metal)`;
  return (
    <svg viewBox="-110 -90 220 180" aria-hidden="true"
      className={`labs-atom mx-auto max-w-full ${compact ? "h-28 w-28" : "h-48 w-60"}`}>
      <defs>
        <radialGradient id={id+"-metal"} cx=".32" cy=".24" r=".78">
          <stop stopColor="#fffdea"/><stop offset=".21" stopColor="#ffe59b"/>
          <stop offset=".54" stopColor="#e7a432"/><stop offset=".86" stopColor="#74400a"/>
          <stop offset="1" stopColor="#ffd475"/>
        </radialGradient>
        <linearGradient id={id+"-wire"} x2="1" y2=".25">
          {["#ffdf87","#80581e","#ffe194","#ac731f","#fff3bd"].map((color,i) =>
            <stop key={color} offset={i/4} stopColor={color}/>)}
        </linearGradient>
        <radialGradient id={id+"-haze"}>
          <stop stopColor="#ffb53c" stopOpacity=".48"/><stop offset="1" stopColor="#fa9d13" stopOpacity="0"/>
        </radialGradient>
      </defs>
      <circle r="78" fill={`url(#${id}-haze)`}/>
      {[-60,0,60].map((angle,i) => (
        <g key={angle} transform={`rotate(${angle})`}>
          <ellipse rx="94" ry="30" fill="none" stroke={`url(#${id}-wire)`} strokeWidth="1.8"/>
          <g transform={`scale(1 .31915) rotate(${[182,350,11][i]})`}>
            <g className="qs-electron">
              <g transform="translate(94 0) scale(1 3.133)">
                <circle r="16" fill={`url(#${id}-haze)`}/><circle r="5" fill={metal}/>
              </g>
            </g>
          </g>
        </g>
      ))}
      <circle className="qs-core" r="19" fill={metal}/>
    </svg>
  );
}
