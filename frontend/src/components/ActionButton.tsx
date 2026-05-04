import type { ButtonHTMLAttributes, ReactNode } from "react";

type Tone = "sun" | "mint" | "rose" | "sky" | "sand" | "amber";

export interface ActionButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  label: string;
  detail: string;
  tone: Tone;
  icon: ReactNode;
}

const toneClasses: Record<Tone, string> = {
  sun: "tone-sun",
  mint: "tone-mint",
  rose: "tone-rose",
  sky: "tone-sky",
  sand: "tone-sand",
  amber: "tone-amber",
};

export function ActionButton({ label, detail, tone, icon, className = "", ...props }: ActionButtonProps) {
  return (
    <button className={`action-button ${toneClasses[tone]} ${className}`.trim()} {...props}>
      <span className="action-button__icon" aria-hidden="true">
        {icon}
      </span>
      <span className="action-button__text">
        <span className="action-button__label">{label}</span>
        <span className="action-button__detail">{detail}</span>
      </span>
    </button>
  );
}
