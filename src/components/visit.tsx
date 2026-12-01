"use client";
import { useEffect, useState } from "react";
import { MapPin, Navigation, Phone } from "lucide-react";
import { t } from "@/lib/content";
import { ADDRESS, DIRECTIONS, hh, HOURS, MAPS, TEL } from "@/lib/site";
import { cn } from "@/lib/utils";
import { Socials } from "./socials";
import { COOL, PLASTER, VisitMap } from "./visit-map";

type Version = "new" | "old";
/** ?visit=new (default) or ?visit=old. When one is chosen, remove the other and the switch. */
const VERSIONS: [Version, string][] = [["new", "New"], ["old", "Old"]];

export function Visit() {
  const [version, setVersion] = useState<Version>("new");
  useEffect(() => {
    if (new URLSearchParams(location.search).get("visit") === "old") setVersion("old");
  }, []);
  const pick = (v: Version) => {
    setVersion(v);
    const url = new URL(location.href);
    url.searchParams.set("visit", v);
    history.replaceState(null, "", url);
  };
  return (
    <section id="visit" className="bg-white">
      {/* compare the two versions of this section; remove together with the losing one */}
      <div className="shell flex justify-end py-5">
        <div role="group" aria-label="Contact section version" className="flex rounded-full bg-white p-1 text-[0.85rem] font-semibold shadow-[inset_0_0_0_1.5px_var(--color-red)]">
          {VERSIONS.map(([v, label]) => (
            <button
              key={v}
              aria-pressed={version === v}
              onClick={() => pick(v)}
              className={cn("min-h-9 rounded-full px-4 transition-colors duration-200 focus-visible:rounded-full", version === v && "bg-water")}
            >
              {label}
            </button>
          ))}
        </div>
      </div>
      {version === "new" ? <Arch /> : <Panel />}
    </section>
  );
}

/* ---------- shared parts ---------- */

const Address = ({ className }: { className?: string }) => (
  <div className={cn("text-lg font-semibold", className)}>
    <a className="link inline-flex items-start gap-2" href={MAPS} target="_blank" rel="noreferrer">
      <MapPin size={20} aria-hidden className="mt-1 shrink-0" />{ADDRESS}
    </a>
  </div>
);

const Actions = ({ className }: { className?: string }) => (
  <div className={cn("flex flex-wrap gap-3", className)}>
    <a className="btn" href={TEL}><Phone size={18} aria-hidden />{t.cta.call}</a>
    <a className="btn btn-line" href={DIRECTIONS} target="_blank" rel="noreferrer"><Navigation size={18} aria-hidden />{t.cta.directions}</a>
  </div>
);

function Hours({ today }: { today: string }) {
  const [day, setDay] = useState(-1);
  useEffect(() => setDay(new Date().getDay()), []);
  return (
    <div id="hours">
      <h3 className="text-[1.6rem] font-bold text-red">{t.visit.hours}</h3>
      <dl className="mt-3">
        {t.visit.order.map(([label, a, b]) => {
          const now = day >= a && day <= b;
          return (
            <div key={label} className={cn("-mx-3 flex items-center justify-between gap-4 rounded-full px-3 py-2", now && today)}>
              <dt>{label}{now && <span className="sr-only">, {t.visit.today}</span>}</dt>
              <dd className="whitespace-nowrap tabular-nums">{hh(HOURS[a][0])}–{hh(HOURS[a][1])}</dd>
            </div>
          );
        })}
      </dl>
    </div>
  );
}

const Facts = ({ className }: { className?: string }) => (
  <dl className={cn("grid content-start gap-4", className)}>
    {t.visit.facts.map(([k, v]) => (
      <div key={k}>
        <dt className="font-semibold text-red">{k}</dt>
        <dd>{v}</dd>
      </div>
    ))}
  </dl>
);

const Follow = ({ className }: { className?: string }) => (
  <div className={cn("flex items-center gap-4", className)}>
    <h3 className="!font-sans text-[1.0625rem] font-semibold">{t.visit.follow}</h3>
    <Socials />
  </div>
);

/* ---------- new: the map in a red arch, the salon's own niche, standing on the footer ---------- */

function Arch() {
  return (
    <div className="shell grid gap-x-[4.5vw] gap-y-12 md:grid-cols-2 lg:grid-cols-[minmax(0,1fr)_minmax(0,40vw)] lg:grid-rows-[auto_1fr] xl:grid-cols-[minmax(0,1fr)_minmax(0,31vw)_minmax(0,1fr)] xl:grid-rows-1">
      <div className="xl:pb-20 xl:pt-[2.5vw]">
        <h2>
          {t.visit.title.split(/(?<=\.) /).map((s) => <span key={s} className="block">{s}</span>)}
        </h2>
        <Address className="mt-6" />
        <Actions className="mt-6" />
        <Follow className="mt-9" />
      </div>

      <div className="order-last mx-auto w-full md:col-span-2 md:max-w-[60vw] lg:order-none lg:col-span-1 lg:col-start-2 lg:row-span-2 lg:row-start-1 lg:max-w-none xl:row-span-1">
        <div className="arch h-full rounded-t-full bg-red px-[clamp(12px,1.5vw,22px)] pt-[clamp(12px,1.5vw,22px)]">
          <div className="relative h-full overflow-hidden rounded-t-full">
            <VisitMap tone={PLASTER} zoomAt="bottom-left" className="aspect-[3/4] md:aspect-[4/5] lg:aspect-auto lg:h-full" />
            <span aria-hidden className="pointer-events-none absolute inset-0 rounded-t-full shadow-[inset_0_14px_34px_rgb(43_40_41/0.22)]" />
          </div>
        </div>
      </div>

      <div className="lg:pb-16 xl:pb-20 xl:pt-[2.5vw]">
        <Hours today="bg-red font-semibold text-white" />
        <Facts className="mt-8 border-t-2 border-red/15 pt-7" />
      </div>
    </div>
  );
}

/* ---------- old: the map beside a blue panel ---------- */

function Panel() {
  return (
    <div className="grid bg-water lg:grid-cols-[minmax(0,1.15fr)_minmax(0,1fr)]">
      <VisitMap tone={COOL} zoomAt="top-right" className="min-h-[52svh] lg:min-h-[44rem]" />
      <div className="flex flex-col justify-center px-5 py-14 sm:px-[4vw] lg:py-16">
        <h2>{t.visit.title}</h2>
        <Address className="mt-5" />
        <Actions className="mt-6" />
        <div className="mt-10 grid gap-x-12 gap-y-10 sm:grid-cols-2">
          <Hours today="bg-white font-semibold" />
          <Facts />
        </div>
        <Follow className="mt-10" />
      </div>
    </div>
  );
}
