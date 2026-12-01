import { cn } from "@/lib/utils";

/** MB ligature: the last stem of the M is the spine of the B. Reads as one line: MB Spa & Beauty. Scales with its font size. */
export function Logo({ className }: { className?: string }) {
  return (
    <span className={cn("inline-flex items-center gap-[0.42em] text-[1.5rem]", className)}>
      <svg viewBox="5 7 30 26" className="h-[1.067em] w-auto" aria-hidden fill="none" stroke="currentColor" strokeWidth="3.4" strokeLinecap="round" strokeLinejoin="round">
        <path d="M7 31V9l7.600 12 7.600-12v22" />
        <path d="M22.200 9h4.500a5.200 5.200 0 0 1 0 10.400h-4.500 5.300a5.800 5.800 0 0 1 0 11.600h-5.300" />
      </svg>
      <span className="whitespace-nowrap font-display font-bold leading-none tracking-[-0.015em]">Spa &amp; Beauty</span>
    </span>
  );
}
