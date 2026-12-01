"use client";
import { useEffect, useRef, useState } from "react";
import NumberFlow from "@number-flow/react"; // https://21st.dev/@barvian/components/number-flow
import { useInView } from "motion/react";
import { GALLERY, t } from "@/lib/content";
import { CurvedSlider } from "./ui/curved-slider";

export function Inside() {
  const ref = useRef<HTMLDivElement>(null);
  const seen = useInView(ref, { once: true, amount: 0.6 });
  const [score, setScore] = useState(1);
  useEffect(() => { if (seen) setScore(4.9); }, [seen]);

  return (
    <section id="inside" className="overflow-hidden py-[clamp(4rem,8vw,7rem)]">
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
          <NumberFlow
            value={score} locales="en" format={{ minimumFractionDigits: 1, maximumFractionDigits: 1 }}
            className="block font-display text-[clamp(5rem,9vw,8.5rem)] font-bold leading-none tracking-[-0.03em] text-red"
          />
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
