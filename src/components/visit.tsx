"use client";
import { useEffect, useState } from "react";
import { MapPin, Navigation, Phone } from "lucide-react";
import { t } from "@/lib/content";
import { ADDRESS, DIRECTIONS, hh, HOURS, MAPS, TEL } from "@/lib/site";
import { cn } from "@/lib/utils";
import { Socials } from "./socials";
import { COOL, VisitMap } from "./visit-map";

/** Opening hours and the notes beside it share one heading style. */
const LABEL = "font-display text-[1.44rem] font-bold leading-tight text-red lg:whitespace-nowrap lg:text-[1.215rem]";

/**
 * The map beside a blue panel. From 1024 up the two sit side by side:
 * 2fr + 3fr splits the width into five parts, two for the map (40 %) and three for the text (60 %).
 */
export function Visit() {
  return (
    <section id="visit" className="grid bg-water lg:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]">
      <VisitMap tone={COOL} zoomAt="top-right" className="min-h-[52svh] lg:min-h-[44rem]" />
      <div className="flex flex-col justify-center px-5 py-14 sm:px-[4vw] lg:py-16">
        <h2>
          {t.visit.title.split(/(?<=\.) /).map((s) => <span key={s} className="block">{s}</span>)}
        </h2>
        <div className="mt-5 text-lg font-semibold">
          <a className="link inline-flex items-start gap-2" href={MAPS} target="_blank" rel="noreferrer">
            <MapPin size={20} aria-hidden className="mt-1 shrink-0" />{ADDRESS}
          </a>
        </div>
        <div className="mt-6 flex flex-wrap gap-3">
          <a className="btn" href={TEL}><Phone size={18} aria-hidden />{t.cta.call}</a>
          <a className="btn btn-line" href={DIRECTIONS} target="_blank" rel="noreferrer"><Navigation size={18} aria-hidden />{t.cta.directions}</a>
        </div>
        {/* the hours take the width they need, so a day never breaks in two; the notes share the rest */}
        <div className="mt-10 grid gap-x-12 gap-y-10 sm:grid-cols-[auto_minmax(0,1fr)] lg:gap-x-[clamp(2rem,3.5vw,3.5rem)] lg:text-[0.9375rem]">
          <Hours />
          <dl className="grid content-start gap-5">
            {t.visit.facts.map(([k, v]) => (
              <div key={k}>
                <dt className={LABEL}>{k}</dt>
                <dd>{v}</dd>
              </div>
            ))}
          </dl>
        </div>
        <div className="mt-10 flex items-center gap-4">
          <h3 className="!font-sans text-[1.0625rem] font-semibold">{t.visit.follow}</h3>
          <Socials />
        </div>
      </div>
    </section>
  );
}

function Hours() {
  const [day, setDay] = useState(-1);
  useEffect(() => setDay(new Date().getDay()), []);
  return (
    <div id="hours">
      <h3 className={LABEL}>{t.visit.hours}</h3>
      <dl className="mt-3">
        {t.visit.order.map(([label, a, b]) => {
          const now = day >= a && day <= b;
          return (
            <div key={label} className={cn("-mx-3 flex items-center justify-between gap-5 rounded-full px-3 py-2", now && "bg-white font-semibold")}>
              <dt className="whitespace-nowrap">{label}{now && <span className="sr-only">, {t.visit.today}</span>}</dt>
              <dd className="whitespace-nowrap tabular-nums">{hh(HOURS[a][0])}–{hh(HOURS[a][1])}</dd>
            </div>
          );
        })}
      </dl>
    </div>
  );
}
