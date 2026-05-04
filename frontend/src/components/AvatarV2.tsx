import { useEffect, useMemo, useState } from "react";
import type { PetAnimation } from "../types";

export type AvatarV2Mood = "idle" | "happy" | "sad" | "sleepy" | "curious" | "eating";

type AvatarV2Props = {
  mood?: AvatarV2Mood;
  age?: number;
  animation?: PetAnimation;
  isDead?: boolean;
  petName: string;
};

function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}

function phaseForAge(age: number): string {
  if (age < 10) {
    return "Phase: Hatchling";
  }
  if (age < 25) {
    return "Phase: Learner";
  }
  if (age < 36) {
    return "Phase: Elder";
  }
  if (age < 48) {
    return "Phase: Ancient";
  }
  return "Phase: Cosmic";
}

function traitsForAge(age: number): string {
  if (age < 5) {
    return "Soft membrane / high elasticity";
  }
  if (age < 12) {
    return "Pigment spotting / foliage branching";
  }
  if (age < 22) {
    return "Sensor hair growth / base weighting";
  }
  if (age < 32) {
    return "Lid heaviness / tone deepening";
  }
  if (age < 44) {
    return "Ancient bloom / crystalline leaves";
  }
  return "Orbit crown / cosmic dust";
}

export function AvatarV2({ mood = "idle", age = 1, animation = "idle", isDead = false, petName }: AvatarV2Props) {
  const [isBlinking, setIsBlinking] = useState(false);
  const boundedAge = clamp(age, 1, 40);
  const isTalking = ["talk", "nod", "gesture", "responding"].includes(animation);
  const effectiveMood: AvatarV2Mood = isDead ? "sad" : mood;

  useEffect(() => {
    const blinkInterval = window.setInterval(() => {
      if (Math.random() > 0.72) {
        setIsBlinking(true);
        window.setTimeout(() => setIsBlinking(false), 150);
      }
    }, 2500);

    return () => window.clearInterval(blinkInterval);
  }, []);

  const geometry = useMemo(() => {
    const growth = (boundedAge - 1) / 39;
    const bodyRadius = 50 + growth * 35;
    const bodyY = 140 - growth * 35;
    const leafScale = 0.5 + growth * 0.8;
    const eyeOffset = growth * 15;
    const lidDepth = Math.max(0, (boundedAge - 22) * 0.4);
    const facialLines = Math.max(0, (boundedAge - 30) * 0.3);
    const r1 = Math.round(153 - growth * 110);
    const g1 = Math.round(246 - growth * 140);
    const b1 = Math.round(228 - growth * 80);
    const sensorCount = Math.floor(boundedAge / 3);

    return {
      growth,
      bodyRadius,
      bodyY,
      leafScale,
      eyeOffset,
      lidDepth,
      facialLines,
      r1,
      g1,
      b1,
      sensorCount,
      skinStart: `rgb(${r1}, ${g1}, ${b1})`,
      skinMiddle: `rgb(${Math.max(0, r1 - 30)}, ${Math.max(0, g1 - 60)}, ${Math.max(0, b1 - 40)})`,
    };
  }, [boundedAge]);

  const spots = [
    { x: 85, y: -25, minAge: 5, radius: 2 + (boundedAge - 5) * 0.2 },
    { x: 120, y: 10, minAge: 12, radius: 1.5 + (boundedAge - 12) * 0.15 },
    { x: 75, y: 35, minAge: 20, radius: 3 + (boundedAge - 20) * 0.1 },
    { x: 105, y: -45, minAge: 32, radius: 1 + (boundedAge - 32) * 0.3 },
  ];

  return (
    <figure className={`avatar-v2 avatar-v2--${effectiveMood} avatar-v2--${animation} ${isDead ? "avatar-v2--dead" : ""}`}>
      <figcaption className="avatar-v2__bio">
        <span className="avatar-v2__phase">
          <span className="avatar-v2__phase-dot" />
          {phaseForAge(boundedAge)}
        </span>
        <span className="avatar-v2__traits">{traitsForAge(boundedAge)}</span>
      </figcaption>

      <div className="avatar-v2__body" aria-label={`${petName} bio avatar, age ${boundedAge}`}>
        <svg viewBox="0 0 200 200" role="img" aria-hidden="true">
          <defs>
            <radialGradient id="avatar-v2-skin" cx="35%" cy="30%" r="75%">
              <stop offset="0%" stopColor={geometry.skinStart} />
              <stop offset="60%" stopColor={geometry.skinMiddle} />
              <stop offset="100%" stopColor="#042f2e" />
            </radialGradient>
          </defs>

          <ellipse
            cx="100"
            cy="192"
            rx={35 + geometry.growth * 45}
            ry={8 + geometry.growth * 10}
            fill="black"
            fillOpacity="0.25"
          />

          <g transform={`translate(100, ${geometry.bodyY - geometry.bodyRadius + 8}) scale(${geometry.leafScale}) translate(-100, -55)`}>
            <path d="M100 55C100 55 115 25 130 35C145 45 115 65 115 65" fill="#4ade80" stroke="#064e3b" strokeWidth="2" />
            <path d="M100 55C100 55 85 25 70 35C55 45 85 65 85 65" fill="#22c55e" stroke="#064e3b" strokeWidth="2" />
            {boundedAge >= 15 ? <path d="M100 55C100 55 100 15 115 20C130 25 110 55 110 55" fill="#86efac" stroke="#064e3b" strokeWidth="1.5" /> : null}
            {boundedAge >= 28 ? <circle cx="100" cy="50" r="5" fill="#fde047" stroke="#854d0e" strokeWidth="1" /> : null}
          </g>

          <g stroke={geometry.skinStart} strokeWidth="1.2" strokeLinecap="round" opacity={Math.min(1, geometry.growth * 2)}>
            {Array.from({ length: geometry.sensorCount }).map((_, index) => {
              const angle = index * (180 / Math.max(1, geometry.sensorCount)) - 90;
              const radians = (angle * Math.PI) / 180;
              const x = 100 + Math.cos(radians) * (geometry.bodyRadius - 2);
              const y = geometry.bodyY + Math.sin(radians) * (geometry.bodyRadius - 2);
              return <line key={index} x1={x} y1={y} x2={x + Math.cos(radians) * 8} y2={y + Math.sin(radians) * 8} />;
            })}
          </g>

          <path
            d={`M100,${geometry.bodyY - geometry.bodyRadius}
              C${100 + geometry.bodyRadius},${geometry.bodyY - geometry.bodyRadius} ${100 + geometry.bodyRadius + (boundedAge > 10 ? (boundedAge - 10) * 0.8 : 0)},${geometry.bodyY + geometry.bodyRadius} 100,${geometry.bodyY + geometry.bodyRadius}
              C${100 - geometry.bodyRadius - (boundedAge > 10 ? (boundedAge - 10) * 0.8 : 0)},${geometry.bodyY + geometry.bodyRadius} ${100 - geometry.bodyRadius},${geometry.bodyY - geometry.bodyRadius} 100,${geometry.bodyY - geometry.bodyRadius}Z`}
            fill="url(#avatar-v2-skin)"
          />

          {spots.map((spot, index) =>
            boundedAge >= spot.minAge ? (
              <circle key={index} cx={spot.x} cy={geometry.bodyY + spot.y} r={Math.max(1, spot.radius)} fill="white" fillOpacity="0.08" />
            ) : null,
          )}

          <g transform={`translate(100, ${geometry.bodyY + geometry.eyeOffset})`}>
            <g opacity={geometry.facialLines / 5} stroke="#042f2e" strokeWidth="1" strokeOpacity="0.2">
              <path d="M-30 15 Q 0 25 30 15" fill="none" />
              <path d="M-25 20 Q 0 28 25 20" fill="none" strokeOpacity="0.1" />
            </g>

            {isBlinking || effectiveMood === "sleepy" ? (
              <g stroke="#042f2e" strokeWidth="4" strokeLinecap="round">
                <line x1={-geometry.bodyRadius * 0.35} y1="0" x2={-geometry.bodyRadius * 0.15} y2="0" />
                <line x1={geometry.bodyRadius * 0.15} y1="0" x2={geometry.bodyRadius * 0.35} y2="0" />
              </g>
            ) : (
              <>
                <path
                  d={`M${-geometry.bodyRadius * 0.4 - 5} -2 Q ${-geometry.bodyRadius * 0.4} ${-8 - geometry.lidDepth} ${-geometry.bodyRadius * 0.4 + 5} -2`}
                  stroke="#042f2e"
                  strokeWidth="2"
                  fill="none"
                  opacity={geometry.lidDepth > 0 ? 0.4 : 0}
                />
                <path
                  d={`M${geometry.bodyRadius * 0.4 - 5} -2 Q ${geometry.bodyRadius * 0.4} ${-8 - geometry.lidDepth} ${geometry.bodyRadius * 0.4 + 5} -2`}
                  stroke="#042f2e"
                  strokeWidth="2"
                  fill="none"
                  opacity={geometry.lidDepth > 0 ? 0.4 : 0}
                />
                <circle cx={-geometry.bodyRadius * 0.4} cy="0" r={4 + geometry.growth * 3} fill="#042f2e" />
                <circle cx={geometry.bodyRadius * 0.4} cy="0" r={4 + geometry.growth * 3} fill="#042f2e" />
                <circle cx={-geometry.bodyRadius * 0.4 - 1.5} cy="-1.5" r="1.5" fill="white" />
                <circle cx={geometry.bodyRadius * 0.4 - 1.5} cy="-1.5" r="1.5" fill="white" />
              </>
            )}

            <g className={isTalking ? "avatar-v2__mouth avatar-v2__mouth--talking" : "avatar-v2__mouth"} transform="translate(0, 22)">
              {effectiveMood === "happy" ? (
                <path d={`M${-8 - geometry.growth * 6} 0 Q 0 ${10 + geometry.growth * 8} ${8 + geometry.growth * 6} 0`} stroke="#042f2e" strokeWidth="3" strokeLinecap="round" />
              ) : effectiveMood === "eating" || isTalking ? (
                <circle r={isTalking ? 4 + geometry.growth * 2 : 3 + boundedAge * 0.2} fill="#042f2e" />
              ) : effectiveMood === "sad" ? (
                <path d="M-8 5 Q 0 -2 8 5" stroke="#042f2e" strokeWidth="2.5" strokeLinecap="round" fill="none" opacity="0.58" />
              ) : (
                <path d="M-6 0 Q 0 4 6 0" stroke="#042f2e" strokeWidth="2.5" strokeLinecap="round" fill="none" opacity="0.5" />
              )}
            </g>
          </g>

          <g transform={`translate(100, ${geometry.bodyY}) scale(${0.7 + geometry.growth * 0.4}) translate(-100, -110)`}>
            <rect x="20" y="110" width="16" height="8" rx="4" fill="#fbbf24" transform={`rotate(${-20 - geometry.growth * 10} 30 114)`} />
            <rect x="164" y="110" width="16" height="8" rx="4" fill="#fbbf24" transform={`rotate(${20 + geometry.growth * 10} 170 114)`} />
            <rect x={70 - geometry.growth * 5} y="175" width={20 + geometry.growth * 10} height="10" rx="5" fill="#fbbf24" />
            <rect x={110 - geometry.growth * 5} y="175" width={20 + geometry.growth * 10} height="10" rx="5" fill="#fbbf24" />
          </g>
        </svg>
      </div>
    </figure>
  );
}
