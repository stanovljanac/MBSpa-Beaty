import { SOCIALS } from "@/lib/site";
import { cn } from "@/lib/utils";

/** Links point at the networks' own accounts until a real client has theirs. */
export function Socials({ className, tone = "red" }: { className?: string; tone?: "red" | "white" }) {
  const ring = cn(
    "grid size-11 place-items-center rounded-full transition-[background-color,box-shadow] duration-200 focus-visible:rounded-full",
    tone === "red"
      ? "bg-white text-red shadow-[inset_0_0_0_1.5px_var(--color-red)] hover:bg-mist hover:shadow-[inset_0_0_0_2.5px_var(--color-red)]"
      : "text-white shadow-[inset_0_0_0_1.5px_rgb(255_255_255/0.6)] hover:bg-white/15 hover:shadow-[inset_0_0_0_2px_#fff]",
  );
  return (
    <div className={cn("flex gap-2.5", className)}>
      <a href={SOCIALS.instagram} target="_blank" rel="noreferrer" aria-label="Instagram" className={ring}>
        <svg viewBox="0 0 24 24" className="size-[21px]" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden>
          <rect x="3" y="3" width="18" height="18" rx="5.2" />
          <circle cx="12" cy="12" r="4.2" />
          <circle cx="17.4" cy="6.6" r="1.1" fill="currentColor" stroke="none" />
        </svg>
      </a>
      <a href={SOCIALS.facebook} target="_blank" rel="noreferrer" aria-label="Facebook" className={ring}>
        <svg viewBox="0 0 24 24" className="size-[21px]" fill="currentColor" aria-hidden>
          <path d="M13.6 21.5v-8h2.7l.5-3.3h-3.2V8.1c0-1 .4-1.700 1.800-1.700h1.600V3.500c-.3 0-1.300-.1-2.400-.1-2.500 0-4.200 1.500-4.200 4.300v2.500H7.600v3.300h2.800v8z" />
        </svg>
      </a>
    </div>
  );
}
