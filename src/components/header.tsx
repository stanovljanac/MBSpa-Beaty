"use client";
import { useEffect, useState } from "react";
import { BadgeCheck, Flower2, Images, MapPin, Phone } from "lucide-react";
import { t } from "@/lib/content";
import { NAME, TEL } from "@/lib/site";
import { cn } from "@/lib/utils";
import { Logo } from "./logo";

const LINKS = [
  { id: "house", label: t.nav.rooms, Icon: Flower2 },
  { id: "why", label: t.nav.why, Icon: BadgeCheck },
  { id: "inside", label: t.nav.inside, Icon: Images },
  { id: "visit", label: t.nav.visit, Icon: MapPin },
];

/** Whether the page left the very top, and which section is being read (-1 on the cover). */
function usePlace() {
  const [place, set] = useState({ scrolled: false, at: -1 });
  useEffect(() => {
    const f = () => {
      const line = innerHeight * 0.4;
      const end = scrollY + innerHeight >= document.documentElement.scrollHeight - 4;
      const at = end
        ? LINKS.length - 1
        : LINKS.findLastIndex(({ id }) => (document.getElementById(id)?.getBoundingClientRect().top ?? Infinity) <= line);
      const scrolled = scrollY > 2;
      set((p) => (p.at === at && p.scrolled === scrolled ? p : { scrolled, at }));
    };
    f();
    addEventListener("scroll", f, { passive: true });
    addEventListener("resize", f);
    return () => {
      removeEventListener("scroll", f);
      removeEventListener("resize", f);
    };
  }, []);
  return place;
}

/** Desktop and 1024: links in the header. Below that the same four links move to a bar within thumb reach. */
export function Header() {
  const { scrolled, at } = usePlace();
  return (
    <>
      <header className={cn("fixed inset-x-0 top-0 z-40 border-b-2 transition-colors duration-150", scrolled ? "border-red bg-white" : "border-transparent")}>
        <div className="shell flex h-(--header) items-center justify-between gap-3 text-red">
          <a href="#top" aria-label={NAME}><Logo className="max-sm:text-[clamp(15px,4.6vw,1.35rem)]" /></a>
          <nav aria-label={t.nav.label} className="hidden items-center gap-[clamp(1.25rem,2.4vw,2rem)] font-semibold text-ink lg:flex">
            {LINKS.map(({ id, label }, i) => (
              <a key={id} href={`#${id}`} aria-current={at === i ? "true" : undefined} className={cn("decoration-2 underline-offset-8 hover:underline", at === i && "underline")}>{label}</a>
            ))}
          </nav>
          {/* from 640 up 10 % smaller than the other buttons; on phones it keeps its 44 px touch height */}
          <a href={TEL} className="btn max-sm:!min-h-11 max-sm:!gap-2 max-sm:!px-[clamp(11px,3.6vw,18px)] max-sm:text-[clamp(13px,3.75vw,1rem)] sm:min-h-[2.7rem] sm:gap-[0.5rem] sm:px-[1.215rem] sm:text-[0.95625rem]">
            <Phone size={17} aria-hidden className="max-[379px]:hidden sm:size-[15.3px]" />
            {t.cta.call}
          </a>
        </div>
      </header>

      <nav id="tabbar" aria-label={t.nav.label} className="fixed inset-x-0 bottom-0 z-40 h-(--bar) border-t-2 border-red bg-white pb-[env(safe-area-inset-bottom)] lg:hidden">
        <div className="relative mx-auto h-full max-w-[44rem]">
          {/* marks the open section; it slides, the words stay as they are */}
          <span aria-hidden className={cn("absolute inset-y-0 left-0 w-1/4 transition-[transform,opacity] duration-500 ease-soft", at < 0 && "opacity-0")} style={{ transform: `translateX(${Math.max(0, at) * 100}%)` }}>
            <span className="absolute left-1/2 top-[0.4rem] h-[1.7rem] w-[3.4rem] -translate-x-1/2 rounded-full bg-water sm:inset-x-2 sm:top-1/2 sm:h-9 sm:w-auto sm:translate-x-0 sm:-translate-y-1/2" />
          </span>
          <ul className="relative grid h-full grid-cols-4">
            {LINKS.map(({ id, label, Icon }, i) => (
              <li key={id}>
                <a
                  href={`#${id}`}
                  aria-current={at === i ? "true" : undefined}
                  className="flex h-full flex-col items-center gap-[0.3rem] pt-[0.55rem] text-[min(0.8rem,3.7vw)] font-semibold leading-none focus-visible:!-outline-offset-4 sm:flex-row sm:justify-center sm:gap-2 sm:pt-0 sm:text-[0.95rem]"
                >
                  <Icon aria-hidden className="size-[1.4rem] shrink-0 text-red sm:size-[1.2rem]" strokeWidth={2} />
                  {label}
                </a>
              </li>
            ))}
          </ul>
        </div>
      </nav>
    </>
  );
}
