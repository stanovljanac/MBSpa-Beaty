import { Check, Minus } from "lucide-react";
import { t } from "@/lib/content";

/**
 * Two lists side by side, read row by row. Nothing moves: the picture of the
 * salon behind them is the only decoration.
 */
export function Why() {
  const w = t.why;
  return (
    <section id="why" className="pt-[clamp(4rem,7vw,6.5rem)]">
      <div className="shell pb-[clamp(1.75rem,3vw,2.75rem)]">
        <h2>{w.title}</h2>
      </div>
      <div className="relative bg-mist">
        <picture>
          <source media="(max-width: 640px)" srcSet="/img/salon-m.webp" />
          <img src="/img/salon.webp" alt="" width={2400} height={1056} loading="lazy" className="absolute inset-x-0 top-0 h-[19rem] w-full object-cover object-[50%_35%] sm:aspect-[2400/1056] sm:h-auto sm:object-center" />
        </picture>
        <div className="relative px-3 pb-3 pt-[clamp(12.5rem,27vw,36rem)] sm:px-[clamp(1.25rem,4vw,4.5rem)] sm:pb-[clamp(1.5rem,4vw,4rem)]">
          <table className="mx-auto w-full max-w-[72rem] table-fixed border-separate border-spacing-0 text-left">
            <thead>
              <tr>
                <th scope="col" className="rounded-tl-2xl bg-white px-3.5 pb-2 pt-5 align-bottom font-display text-[clamp(1.35rem,2.5vw,2.1rem)] font-bold leading-none tracking-[-0.015em] text-ink sm:px-[clamp(1.25rem,3vw,2.75rem)] sm:pt-8">{w.left}</th>
                <th scope="col" className="rounded-tr-2xl bg-red px-3.5 pb-2 pt-5 align-bottom font-display text-[clamp(1.35rem,2.5vw,2.1rem)] font-bold leading-none tracking-[-0.015em] text-white sm:px-[clamp(1.25rem,3vw,2.75rem)] sm:pt-8">{w.right}</th>
              </tr>
            </thead>
            <tbody className="text-[0.98rem] leading-snug sm:text-[clamp(1.05rem,1.5vw,1.3rem)]">
              {w.rows.map(([a, b], i) => {
                const last = i === w.rows.length - 1;
                return (
                  <tr key={a}>
                    <td className={`bg-white px-3.5 align-top sm:px-[clamp(1.25rem,3vw,2.75rem)] ${last ? "rounded-bl-2xl pb-5 sm:pb-8" : ""}`}>
                      <span className="flex gap-2.5 border-t-2 border-mist py-3.5 sm:gap-4 sm:py-[1.15rem]">
                        <Minus aria-hidden className="mt-[0.15em] size-[1.1em] shrink-0" strokeWidth={2.5} />
                        {a}
                      </span>
                    </td>
                    <td className={`bg-red px-3.5 align-top text-white sm:px-[clamp(1.25rem,3vw,2.75rem)] ${last ? "rounded-br-2xl pb-5 sm:pb-8" : ""}`}>
                      <span className="flex gap-2.5 border-t-2 border-white/25 py-3.5 font-semibold sm:gap-4 sm:py-[1.15rem]">
                        <Check aria-hidden className="mt-[0.15em] size-[1.1em] shrink-0" strokeWidth={3} />
                        {b}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  );
}
