"use client";
import { useEffect, useRef, useState } from "react";
import NumberFlow from "@number-flow/react"; // https://21st.dev/@barvian/components/number-flow
import { useInView } from "motion/react";
import { GALLERY, t } from "@/lib/content";
import { cn } from "@/lib/utils";
import { CurvedSlider } from "./ui/curved-slider";

/** Five stars on a low arch beside the score, each turned to follow the curve. */
const ARCH = [10, 30, 50, 70, 90].map((x, i) => {
  const d = x - 50;
  return { x, y: 13 + 0.0075 * d * d, r: [7, 8.5, 10, 8.5, 7][i], tilt: (Math.atan(0.015 * d) * 180) / Math.PI };
});
const star = (r: number) =>
  Array.from({ length: 10 }, (_, i) => {
    const a = ((i * 36 - 90) * Math.PI) / 180, k = i % 2 ? r * 0.48 : r;
    return `${(k * Math.cos(a)).toFixed(2)},${(k * Math.sin(a)).toFixed(2)}`;
  }).join(" ");

/** Decoration only: the stars light up one after another while the score counts. */
function Stars({ on, className }: { on: boolean; className?: string }) {
  return (
    <svg viewBox="0 0 100 34" aria-hidden className={className} fill="currentColor" stroke="currentColor" strokeWidth="1.6" strokeLinejoin="round">
      {ARCH.map(({ x, y, r, tilt }, i) => (
        <g key={x} transform={`translate(${x} ${y.toFixed(1)}) rotate(${tilt.toFixed(1)})`}>
          <polygon
            points={star(r)}
            className={cn("origin-center transition-[opacity,scale] duration-500 ease-soft [transform-box:fill-box]", on ? "scale-100 opacity-100" : "scale-50 opacity-0")}
            style={{ transitionDelay: `${250 + i * 130}ms` }}
          />
        </g>
      ))}
    </svg>
  );
}

export function Inside() {
  const ref = useRef<HTMLDivElement>(null);
  const seen = useInView(ref, { once: true, amount: 0.6 });
  const [score, setScore] = useState(1);
  useEffect(() => { if (seen) setScore(4.9); }, [seen]);

  // no bottom padding: the next section brings its own space
  return (
    <section id="inside" className="overflow-hidden pt-[clamp(4rem,8vw,7rem)]">
      <div className="shell">
        <h2>{t.inside.title}</h2>
      </div>
      <CurvedSlider
        label={t.inside.title}
        className="mt-2 h-[clamp(250px,21vw,400px)]"
        itemClassName="w-[62vw] -mt-[calc(62vw*0.36)] sm:w-[36vw] sm:-mt-[calc(36vw*0.36)] lg:w-[calc((100vw-64px)/4.4)] lg:-mt-[calc((100vw-64px)/4.4*0.36)]"
      >
        {(copy) => GALLERY.map((g, i) => (
          <figure key={g} className="group relative aspect-[25/18] overflow-hidden rounded-[10px] bg-mist">
            <img
              src={`/img/${g}.webp`} alt={copy ? "" : t.inside.alts[i]} width={880} height={660} loading="lazy" draggable={false}
              className="absolute inset-y-0 left-[-6%] h-full w-[112%] max-w-none object-cover"
              style={{ transform: "translateX(var(--shift, 0))" }}
            />
            <figcaption className="absolute bottom-3 left-3 rounded-full bg-white px-3 py-0.5 text-[0.92rem] font-semibold text-ink transition-opacity duration-300 lg:opacity-0 lg:group-hover:opacity-100">
              {t.inside.captions[i]}
            </figcaption>
          </figure>
        ))}
      </CurvedSlider>

      <div ref={ref} className="shell mt-8 grid gap-x-12 gap-y-10 xl:grid-cols-[auto_1fr] xl:items-center">
        <div className="xl:pr-6">
          <div className="flex items-start gap-[0.07em] text-[clamp(5rem,9vw,8.5rem)]">
            <NumberFlow
              value={score} locales="en" format={{ minimumFractionDigits: 1, maximumFractionDigits: 1 }}
              className="block font-display font-bold leading-none tracking-[-0.03em] text-red"
            />
            <Stars on={seen} className="mt-[0.03em] h-[0.3em] w-auto shrink-0 text-red" />
          </div>
          <div>{t.inside.rating}</div>
        </div>
        <ul className="grid gap-8 md:grid-cols-3">
          {t.inside.quotes.map(([q, who]) => (
            <li key={who}>
              <figure>
                <blockquote className="font-display text-[1.45rem] font-semibold leading-[1.22] tracking-[-0.01em]">“{q}”</blockquote>
                <figcaption className="mt-3">{who}</figcaption>
              </figure>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
