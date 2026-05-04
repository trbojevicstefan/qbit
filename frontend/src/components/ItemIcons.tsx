import type { SVGProps } from "react";

export type ItemIconComponent = (props: SVGProps<SVGSVGElement>) => JSX.Element;

export function GlowFilters() {
  return (
    <svg className="svg-filter-defs" aria-hidden="true" focusable="false" style={{ position: "absolute", width: 0, height: 0, overflow: "hidden" }}>
      <defs>
        <filter id="softGlow" x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation="1.5" result="blur" />
          <feComposite in="SourceGraphic" in2="blur" operator="over" />
        </filter>
        <filter id="outerGlow" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="2" result="blur" />
          <feColorMatrix type="matrix" values="0 0 0 0 0   0 0 0 0 0   0 0 0 0 0  0 0 0 0.3 0" />
          <feMerge>
            <feMergeNode />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>
    </svg>
  );
}

export function SoftBowlIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path d="M12 28C12 28 12 48 32 48C52 48 52 28 52 28H12Z" fill="#FCD34D" fillOpacity="0.8" filter="url(#softGlow)" />
      <ellipse cx="32" cy="28" rx="20" ry="4" fill="#FDE68A" />
      <path d="M12 28C12 38 21 48 32 48C43 48 52 38 52 28" stroke="#FBBF24" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

export function ToyBlockIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <rect x="16" y="16" width="32" height="32" rx="4" fill="#F87171" fillOpacity="0.8" filter="url(#softGlow)" />
      <path d="M16 24H48M24 16V48M40 16V48M16 40H48" stroke="#FECACA" strokeWidth="1.5" strokeOpacity="0.5" />
      <rect x="16" y="16" width="32" height="32" rx="4" stroke="#EF4444" strokeWidth="2" />
    </svg>
  );
}

export function SoapBubbleIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <circle cx="32" cy="32" r="22" fill="#2DD4BF" fillOpacity="0.4" filter="url(#softGlow)" />
      <circle cx="32" cy="32" r="22" stroke="#99F6E4" strokeWidth="2" />
      <path d="M42 22C44 24 45 27 45 30" stroke="white" strokeWidth="3" strokeLinecap="round" strokeOpacity="0.6" />
      <circle cx="24" cy="24" r="3" fill="white" fillOpacity="0.5" />
    </svg>
  );
}

export function BlanketIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path
        d="M14 20C14 17.7909 15.7909 16 18 16H46C48.2091 16 50 17.7909 50 20V44C50 46.2091 48.2091 48 46 48H18C15.7909 48 14 46.2091 14 44V20Z"
        fill="#60A5FA"
        fillOpacity="0.8"
        filter="url(#softGlow)"
      />
      <path d="M14 28H50M14 36H50" stroke="#DBEAFE" strokeWidth="2" strokeOpacity="0.4" />
      <path
        d="M14 20C14 17.7909 15.7909 16 18 16H46C48.2091 16 50 17.7909 50 20V44C50 46.2091 48.2091 48 46 48H18C15.7909 48 14 46.2091 14 44V20Z"
        stroke="#3B82F6"
        strokeWidth="2"
      />
    </svg>
  );
}

export function FlashCardIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <rect x="18" y="14" width="28" height="36" rx="3" fill="#FBBF24" fillOpacity="0.8" filter="url(#softGlow)" />
      <rect x="18" y="14" width="28" height="36" rx="3" stroke="#D97706" strokeWidth="2" />
      <path d="M26 28L32 22L38 28M26 36L32 42L38 36" stroke="#FEF3C7" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export function StoryBookIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path d="M20 12H46V48H20C17.7909 48 16 46.2091 16 44V16C16 13.7909 17.7909 12 20 12Z" fill="#818CF8" fillOpacity="0.8" filter="url(#softGlow)" />
      <path d="M20 12H46V48H20C17.7909 48 16 46.2091 16 44V16C16 13.7909 17.7909 12 20 12Z" stroke="#4F46E5" strokeWidth="2" />
      <path d="M22 12V48" stroke="#C7D2FE" strokeWidth="1" />
      <rect x="28" y="20" width="12" height="2" rx="1" fill="#EEF2FF" />
      <rect x="28" y="26" width="12" height="2" rx="1" fill="#EEF2FF" />
      <rect x="28" y="32" width="8" height="2" rx="1" fill="#EEF2FF" />
    </svg>
  );
}

export function PuzzlePieceIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path d="M44 32C44 29.7909 45.7909 28 48 28C50.2091 28 52 29.7909 52 32C52 34.2091 50.2091 36 48 36C45.7909 36 44 34.2091 44 32Z" fill="#34D399" />
      <path
        d="M20 20H32C34.2091 20 36 18.2091 36 16C36 13.7909 34.2091 12 32 12C29.7909 12 28 13.7909 28 16C28 18.2091 26.2091 20 24 20H16V44H44V36C41.7909 36 40 34.2091 40 32C40 29.7909 41.7909 28 44 28V20H20Z"
        fill="#34D399"
        fillOpacity="0.8"
        filter="url(#softGlow)"
        stroke="#059669"
        strokeWidth="2"
      />
    </svg>
  );
}

export function CoffeeIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path d="M44 28C48 28 50 30 50 33C50 36 48 38 44 38" stroke="#D1FAE5" strokeWidth="3" strokeLinecap="round" />
      <path d="M18 24H44V40C44 44.4183 40.4183 48 36 48H26C21.5817 48 18 44.4183 18 40V24Z" fill="#A78BFA" fillOpacity="0.8" filter="url(#softGlow)" />
      <path d="M18 24H44V40C44 44.4183 40.4183 48 36 48H26C21.5817 48 18 44.4183 18 40V24Z" stroke="#7C3AED" strokeWidth="2" />
      <path d="M26 12C26 12 27 16 26 18M32 10C32 10 33 14 32 16M38 12C38 12 39 16 38 18" stroke="#DDD6FE" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

export function SmokeBreakIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <rect x="12" y="30" width="36" height="6" rx="1" fill="#F3F4F6" filter="url(#softGlow)" />
      <rect x="42" y="30" width="6" height="6" fill="#FBBF24" />
      <path d="M52 24C52 24 56 22 56 26C56 30 52 28 52 28" stroke="#94A3B8" strokeWidth="2" strokeLinecap="round" strokeDasharray="2 2" />
      <rect x="12" y="30" width="36" height="6" rx="1" stroke="#94A3B8" strokeWidth="1" />
    </svg>
  );
}

export function BreathingBreakIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path d="M20 48C20 48 24 48 28 44C32 40 32 32 32 28C32 24 28 16 20 16" stroke="#22D3EE" strokeWidth="3" strokeLinecap="round" filter="url(#softGlow)" />
      <path d="M38 28H52M42 34H48M42 22H48" stroke="#A5F3FC" strokeWidth="2" strokeLinecap="round" strokeOpacity="0.6" />
      <circle cx="24" cy="28" r="2" fill="#22D3EE" />
    </svg>
  );
}

export function MemoryJournalIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <rect x="18" y="12" width="30" height="40" rx="5" fill="#7DD3FC" fillOpacity="0.74" filter="url(#softGlow)" />
      <rect x="18" y="12" width="30" height="40" rx="5" stroke="#0284C7" strokeWidth="2" />
      <path d="M24 12V52" stroke="#E0F2FE" strokeWidth="2" strokeOpacity="0.55" />
      <path d="M31 25C31 21 36 20 38 23C40 20 45 21 45 25C45 29 38 33 38 33C38 33 31 29 31 25Z" fill="#F0FDFA" fillOpacity="0.78" />
      <path d="M31 41H41M31 46H38" stroke="#E0F2FE" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

export function StudyDeskIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <rect x="12" y="30" width="40" height="8" rx="3" fill="#FDBA74" fillOpacity="0.86" filter="url(#softGlow)" />
      <path d="M16 38L14 52M48 38L50 52" stroke="#9A3412" strokeWidth="3" strokeLinecap="round" />
      <path d="M22 30V19C22 16.7909 23.7909 15 26 15H42V30" stroke="#FED7AA" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
      <rect x="26" y="19" width="15" height="11" rx="2" fill="#0EA5E9" fillOpacity="0.45" />
      <path d="M13 30H51" stroke="#C2410C" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

export function EspressoIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path d="M42 32C46 32 48 34 48 37C48 40 46 42 42 42" stroke="#FDE68A" strokeWidth="3" strokeLinecap="round" />
      <path d="M20 28H42V42C42 45.3137 39.3137 48 36 48H26C22.6863 48 20 45.3137 20 42V28Z" fill="#F59E0B" fillOpacity="0.86" filter="url(#softGlow)" />
      <path d="M20 28H42V42C42 45.3137 39.3137 48 36 48H26C22.6863 48 20 45.3137 20 42V28Z" stroke="#92400E" strokeWidth="2" />
      <ellipse cx="31" cy="28" rx="11" ry="3" fill="#7C2D12" fillOpacity="0.82" />
      <path d="M27 13C25 17 28 18 26 22M34 12C32 16 35 18 33 22M40 14C38 18 41 19 39 23" stroke="#FEF3C7" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

export function CigarBreakIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <rect x="12" y="31" width="38" height="8" rx="4" fill="#B45309" fillOpacity="0.9" filter="url(#softGlow)" />
      <rect x="42" y="31" width="8" height="8" rx="3" fill="#FDE68A" fillOpacity="0.88" />
      <path d="M14 35H39" stroke="#FED7AA" strokeWidth="2" strokeLinecap="round" strokeOpacity="0.55" />
      <path d="M52 27C55 24 58 26 57 29C56 32 52 31 54 35" stroke="#99F6E4" strokeWidth="2" strokeLinecap="round" strokeDasharray="2 3" />
      <path d="M49 31C52 31 52 39 49 39" stroke="#F97316" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

export function SkillChimeIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path d="M32 12L46 20V36C46 43.732 39.732 50 32 50C24.268 50 18 43.732 18 36V20L32 12Z" fill="#A7F3D0" fillOpacity="0.76" filter="url(#softGlow)" />
      <path d="M32 12L46 20V36C46 43.732 39.732 50 32 50C24.268 50 18 43.732 18 36V20L32 12Z" stroke="#059669" strokeWidth="2" strokeLinejoin="round" />
      <path d="M32 22V36M25 29H39" stroke="#064E3B" strokeWidth="3" strokeLinecap="round" />
      <path d="M18 21L13 17M46 21L51 17M21 48L17 53M43 48L47 53" stroke="#D1FAE5" strokeWidth="2" strokeLinecap="round" strokeOpacity="0.7" />
      <circle cx="32" cy="41" r="3" fill="#FDE047" />
    </svg>
  );
}

export function HeartPatIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path
        d="M32 48L28.6 44.9C16.6 34 8 26.2 8 17C8 9.5 13.9 3.6 21.4 3.6C25.6 3.6 29.7 5.6 32 8.7C34.3 5.6 38.4 3.6 42.6 3.6C50.1 3.6 56 9.5 56 17C56 26.2 47.4 34 35.4 44.9L32 48Z"
        fill="#FB7185"
        fillOpacity="0.8"
        filter="url(#softGlow)"
      />
      <path
        d="M32 48L28.6 44.9C16.6 34 8 26.2 8 17C8 9.5 13.9 3.6 21.4 3.6C25.6 3.6 29.7 5.6 32 8.7C34.3 5.6 38.4 3.6 42.6 3.6C50.1 3.6 56 9.5 56 17C56 26.2 47.4 34 35.4 44.9L32 48Z"
        stroke="#E11D48"
        strokeWidth="2"
      />
      <path d="M38 28C42 28 44 26 44 26M38 34C42 34 44 32 44 32" stroke="white" strokeWidth="2" strokeLinecap="round" strokeOpacity="0.5" />
    </svg>
  );
}

export function WarmShellIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path
        d="M32 50C21 50 14 42 14 32C14 19 23 10 32 10C41 10 50 19 50 32C50 42 43 50 32 50Z"
        fill="#FCD34D"
        fillOpacity="0.86"
        filter="url(#softGlow)"
      />
      <path d="M22 29C22 24 26 20 32 20C38 20 42 24 42 29C42 34 38 38 32 38C26 38 22 34 22 29Z" fill="#FEF3C7" fillOpacity="0.88" />
      <path d="M18 34C22 41 27 45 32 45C37 45 42 41 46 34" stroke="#FB923C" strokeWidth="2.5" strokeLinecap="round" />
      <path d="M32 10C41 10 50 19 50 32C50 42 43 50 32 50C21 50 14 42 14 32C14 19 23 10 32 10Z" stroke="#F59E0B" strokeWidth="2" />
    </svg>
  );
}

export function MilkBottleIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path d="M28 10H36V18L40 24V46C40 50 37 53 32 53C27 53 24 50 24 46V24L28 18V10Z" fill="#E0F2FE" fillOpacity="0.92" filter="url(#softGlow)" />
      <path d="M28 10H36V18L40 24V46C40 50 37 53 32 53C27 53 24 50 24 46V24L28 18V10Z" stroke="#38BDF8" strokeWidth="2" strokeLinejoin="round" />
      <path d="M27 30H37V46C37 48.5 35 50 32 50C29 50 27 48.5 27 46V30Z" fill="#BFDBFE" fillOpacity="0.82" />
      <rect x="27" y="6" width="10" height="6" rx="2" fill="#FDE68A" stroke="#F59E0B" strokeWidth="2" />
      <path d="M28 18H36" stroke="#BAE6FD" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

export function MusicBoxIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <rect x="14" y="28" width="36" height="22" rx="5" fill="#F9A8D4" fillOpacity="0.82" filter="url(#softGlow)" />
      <path d="M22 28V20C22 15 28 12 32 17C36 12 42 15 42 20V28" stroke="#FCE7F3" strokeWidth="3" strokeLinecap="round" />
      <path d="M20 38H44M26 45H38" stroke="#9D174D" strokeWidth="2" strokeLinecap="round" strokeOpacity="0.55" />
      <circle cx="48" cy="19" r="5" fill="#FDE047" stroke="#A16207" strokeWidth="2" />
    </svg>
  );
}

export function FruitSnackIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <circle cx="31" cy="34" r="18" fill="#FB7185" fillOpacity="0.86" filter="url(#softGlow)" />
      <path d="M31 18C32 11 38 10 42 14" stroke="#22C55E" strokeWidth="3" strokeLinecap="round" />
      <path d="M34 15C39 13 43 16 45 21C39 21 35 19 34 15Z" fill="#86EFAC" stroke="#15803D" strokeWidth="1.5" />
      <circle cx="25" cy="30" r="3" fill="#FFE4E6" fillOpacity="0.74" />
      <path d="M20 42C26 48 38 48 44 40" stroke="#BE123C" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

export function WaterCupIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path d="M20 14H44L40 50H24L20 14Z" fill="#BAE6FD" fillOpacity="0.36" stroke="#38BDF8" strokeWidth="2" filter="url(#softGlow)" />
      <path d="M23 29H41L39 50H25L23 29Z" fill="#38BDF8" fillOpacity="0.62" />
      <path d="M25 22H39" stroke="#E0F2FE" strokeWidth="2" strokeLinecap="round" />
      <circle cx="38" cy="36" r="2" fill="#E0F2FE" fillOpacity="0.9" />
    </svg>
  );
}

export function RubberDuckIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path d="M18 42C18 34 24 28 32 28H43C49 28 54 33 54 39C54 46 48 50 39 50H24C20 50 18 47 18 42Z" fill="#FDE047" filter="url(#softGlow)" />
      <circle cx="27" cy="25" r="11" fill="#FDE047" />
      <path d="M16 26L8 23L16 20" fill="#FB923C" stroke="#C2410C" strokeWidth="2" strokeLinejoin="round" />
      <circle cx="30" cy="23" r="2" fill="#111827" />
      <path d="M31 40C35 43 43 43 47 39" stroke="#A16207" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

export function BubbleBathIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path d="M13 34H51V43C51 48 47 52 42 52H22C17 52 13 48 13 43V34Z" fill="#67E8F9" fillOpacity="0.55" stroke="#0891B2" strokeWidth="2" />
      <circle cx="18" cy="30" r="7" fill="#CCFBF1" fillOpacity="0.72" filter="url(#softGlow)" />
      <circle cx="30" cy="27" r="9" fill="#F0FDFA" fillOpacity="0.76" />
      <circle cx="43" cy="31" r="8" fill="#CCFBF1" fillOpacity="0.74" />
      <path d="M22 44H42" stroke="#E0F2FE" strokeWidth="2" strokeLinecap="round" strokeOpacity="0.8" />
    </svg>
  );
}

export function SoftTowelIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path d="M16 17H48V45C48 50 44 53 39 50L32 46L25 50C20 53 16 50 16 45V17Z" fill="#F0FDFA" fillOpacity="0.82" filter="url(#softGlow)" />
      <path d="M16 17H48V45C48 50 44 53 39 50L32 46L25 50C20 53 16 50 16 45V17Z" stroke="#2DD4BF" strokeWidth="2" strokeLinejoin="round" />
      <path d="M23 26H41M23 34H41M24 42H31" stroke="#99F6E4" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

export function IdeaSeedIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path d="M32 50C41 43 46 35 46 27C46 18 40 12 32 12C24 12 18 18 18 27C18 35 23 43 32 50Z" fill="#A7F3D0" fillOpacity="0.82" filter="url(#softGlow)" />
      <path d="M32 50C41 43 46 35 46 27C46 18 40 12 32 12C24 12 18 18 18 27C18 35 23 43 32 50Z" stroke="#059669" strokeWidth="2" />
      <path d="M32 42V26M32 31C28 26 24 25 21 26M32 35C37 31 41 31 44 33" stroke="#064E3B" strokeWidth="2.5" strokeLinecap="round" />
      <circle cx="32" cy="20" r="3" fill="#FDE047" />
    </svg>
  );
}

export function TeaCupIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <path d="M44 29C49 29 52 32 52 36C52 40 49 43 44 43" stroke="#DCFCE7" strokeWidth="3" strokeLinecap="round" />
      <path d="M17 27H44V42C44 46 40 50 36 50H25C21 50 17 46 17 42V27Z" fill="#86EFAC" fillOpacity="0.78" filter="url(#softGlow)" />
      <path d="M17 27H44V42C44 46 40 50 36 50H25C21 50 17 46 17 42V27Z" stroke="#15803D" strokeWidth="2" />
      <path d="M25 13C23 17 27 19 25 23M32 12C30 16 34 18 32 23M39 14C37 18 41 20 39 24" stroke="#DCFCE7" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

export function FocusTimerIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <circle cx="32" cy="34" r="18" fill="#C4B5FD" fillOpacity="0.78" filter="url(#softGlow)" />
      <path d="M26 12H38M32 16V20M45 21L49 17" stroke="#EDE9FE" strokeWidth="3" strokeLinecap="round" />
      <circle cx="32" cy="34" r="18" stroke="#6D28D9" strokeWidth="2" />
      <path d="M32 34V24M32 34L40 39" stroke="#312E81" strokeWidth="3" strokeLinecap="round" />
      <circle cx="32" cy="34" r="3" fill="#312E81" />
    </svg>
  );
}

export function WeightedBlanketIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" {...props}>
      <rect x="13" y="15" width="38" height="36" rx="6" fill="#93C5FD" fillOpacity="0.78" filter="url(#softGlow)" />
      <path d="M13 27H51M25 15V51M38 15V51" stroke="#DBEAFE" strokeWidth="2" strokeOpacity="0.65" />
      <circle cx="25" cy="27" r="2" fill="#1D4ED8" fillOpacity="0.55" />
      <circle cx="38" cy="39" r="2" fill="#1D4ED8" fillOpacity="0.55" />
      <rect x="13" y="15" width="38" height="36" rx="6" stroke="#2563EB" strokeWidth="2" />
    </svg>
  );
}

export const itemIcons: Partial<Record<string, ItemIconComponent>> = {
  shell_warmth: WarmShellIcon,
  milk_bottle: MilkBottleIcon,
  soft_food_bowl: SoftBowlIcon,
  fruit_snack: FruitSnackIcon,
  water_cup: WaterCupIcon,
  toy_block: ToyBlockIcon,
  rubber_duck: RubberDuckIcon,
  soap_bubble: SoapBubbleIcon,
  bubble_bath: BubbleBathIcon,
  soft_towel: SoftTowelIcon,
  blanket: BlanketIcon,
  weighted_blanket: WeightedBlanketIcon,
  music_box: MusicBoxIcon,
  flash_card: FlashCardIcon,
  story_book: StoryBookIcon,
  puzzle_piece: PuzzlePieceIcon,
  idea_seed: IdeaSeedIcon,
  tea_cup: TeaCupIcon,
  coffee_cup: CoffeeIcon,
  smoke_break: SmokeBreakIcon,
  breathing_break: BreathingBreakIcon,
  memory_journal: MemoryJournalIcon,
  study_desk: StudyDeskIcon,
  focus_timer: FocusTimerIcon,
  espresso_shot: EspressoIcon,
  cigar_break: CigarBreakIcon,
  skill_chime: SkillChimeIcon,
  aura_lantern: SkillChimeIcon,
  mentor_scroll: StoryBookIcon,
  sleeping_moss: WeightedBlanketIcon,
  crystal_seed: IdeaSeedIcon,
  constellation_map: PuzzlePieceIcon,
  deep_tea: TeaCupIcon,
  star_chime: SkillChimeIcon,
  orbit_glass: FocusTimerIcon,
  quiet_comet: ToyBlockIcon,
  heart_pat: HeartPatIcon,
};
