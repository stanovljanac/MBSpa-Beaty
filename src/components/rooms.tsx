"use client";
import { useCallback, useEffect, useRef, useState } from "react";
import { ChevronLeft, MousePointerClick, Phone, Plus } from "lucide-react";
import { fromPrice, money, ROOM_IDS, t, type RoomId } from "@/lib/content";
import { TEL } from "@/lib/site";
import type { House } from "@/three/house";
import { cn } from "@/lib/utils";

const EVENT = "mb:room";
/** Six columns and one long floor from here up; a list and a two-floor house below. Same as xl in globals.css. */
const WIDE = "(min-width: 1280px)";
/** Cover objects use this to open a room further down the page. */
export function goToRoom(id: RoomId) {
  dispatchEvent(new CustomEvent(EVENT, { detail: id }));
}

/** Treatments with placeholder prices. */
function Treatments({ id, className }: { id: RoomId; className?: string }) {
  return (
    <ul className={className}>
      {t.rooms.list[id].items.map((it) => (
        <li key={it.name} className="flex items-baseline gap-3 border-t-2 border-red/15 py-2 first:border-t-0">
          <span className="min-w-0 flex-1 font-medium leading-snug">
            {it.name}
            {it.min > 0 && <span className="ml-2 whitespace-nowrap text-[0.92em] font-normal">{it.min} {t.rooms.min}</span>}
          </span>
          <span className="whitespace-nowrap font-semibold">{money(it.price)}</span>
        </li>
      ))}
    </ul>
  );
}

const Book = ({ className }: { className?: string }) => (
  <a href={TEL} className={cn("btn !min-h-11", className)}><Phone size={16} aria-hidden />{t.cta.book}</a>
);

/** Face of one desktop column: plus, pitch, name and price. */
function Column({ id, state }: { id: RoomId; state: "rest" | "open" | "shut" }) {
  const r = t.rooms.list[id];
  return (
    <span className={cn("flex h-full flex-col", state === "shut" ? "p-[0.8em]" : "p-[1em]")}>
      <span className={cn("grid size-[2.25em] shrink-0 place-items-center rounded-full bg-red text-white transition-transform duration-500 ease-soft", state === "open" && "rotate-45")}>
        <Plus aria-hidden className="size-[1.2em]" strokeWidth={2.5} />
      </span>
      {state === "rest" && <span aria-hidden className="room-pitch mt-[0.7em] block leading-[1.3]">{r.pitch}</span>}
      <span className="mt-auto pt-[1em]">
        <span className={cn("block font-display font-bold tracking-[-0.01em] text-red", state === "shut" ? "text-[1.15em]" : "text-[1.5em]", "leading-[1.05]")}>{r.name}</span>
        <span className="mt-[0.2em] block whitespace-nowrap">{fromPrice(id)}</span>
      </span>
    </span>
  );
}

export function Rooms() {
  const [room, setRoom] = useState<RoomId | null>(null);
  const [over, setOver] = useState<RoomId | null>(null);
  const [progress, setProgress] = useState(0);
  const [failed, setFailed] = useState(false);
  const canvas = useRef<HTMLCanvasElement>(null);
  const wrap = useRef<HTMLDivElement>(null);
  const cols = useRef<HTMLDivElement>(null);
  const list = useRef<HTMLDivElement>(null);
  const house = useRef<House | null>(null);
  const spots = useRef<Record<string, HTMLButtonElement | null>>({});
  const current = useRef<RoomId | null>(null);

  /** Brings the room's text under the header with the house below it, unless both are already in view. */
  const reveal = useCallback(() => {
    const info = matchMedia(WIDE).matches ? cols.current : list.current;
    if (!info || !wrap.current) return;
    const head = (document.querySelector("header")?.offsetHeight ?? 72) + 12;
    const floor = innerHeight - (document.getElementById("tabbar")?.offsetHeight ?? 0);
    const top = info.getBoundingClientRect().top;
    if (top >= head - 1 && wrap.current.getBoundingClientRect().bottom <= floor + 1) return;
    scrollTo({ top: scrollY + top - head });
  }, []);
  const choose = useCallback((id: RoomId | null) => {
    current.current = id;
    setRoom(id);
    house.current?.focus(id);
    if (id) reveal();
  }, [reveal]);
  const toggle = (id: RoomId) => choose(current.current === id ? null : id);

  useEffect(() => {
    const f = (e: Event) => choose((e as CustomEvent<RoomId>).detail);
    addEventListener(EVENT, f);
    return () => removeEventListener(EVENT, f);
  }, [choose]);

  useEffect(() => {
    let dead = false, m: House | null = null, ro: ResizeObserver | undefined, io: IntersectionObserver | undefined;
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const boot = async () => {
      const { House } = await import("@/three/house");
      if (dead || !canvas.current || !wrap.current) return;
      try {
        m = new House(canvas.current, calm, (p) => !dead && setProgress(p));
      } catch {
        setFailed(true);
        return;
      }
      house.current = m;
      let wide = true;
      const size = () => {
        if (!wrap.current || !cols.current) return;
        wide = matchMedia(WIDE).matches;
        const pad = parseFloat(getComputedStyle(cols.current).paddingLeft) || 0;
        m?.resize(wrap.current.clientWidth, wrap.current.clientHeight, pad, wide);
      };
      size();
      m.focus(current.current);
      // names stand on the floor of the long house, and on the edge between the two floors
      const frame = () =>
        m?.anchors().forEach(({ id, x, y }) => {
          const el = spots.current[id];
          if (el) el.style.transform = `translate(${x}px, ${y}px) translate(-50%, ${wide ? "calc(-100% - 9px)" : "-50%"})`;
        });
      ro = new ResizeObserver(size);
      ro.observe(wrap.current);
      io = new IntersectionObserver(([e]) => (e.isIntersecting ? m?.start(frame) : m?.stop()));
      io.observe(wrap.current);
      frame();
    };
    // load the models only when the reader is getting close
    const near = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return;
      near.disconnect();
      boot();
    }, { rootMargin: "1200px" });
    near.observe(wrap.current!);
    return () => {
      dead = true;
      near.disconnect();
      ro?.disconnect();
      io?.disconnect();
      m?.dispose();
      house.current = null;
    };
  }, []);

  const at = (e: React.PointerEvent | React.MouseEvent) => {
    const r = wrap.current!.getBoundingClientRect();
    return [e.clientX - r.left, e.clientY - r.top] as const;
  };

  return (
    <section id="house" className="bg-white pt-[clamp(2.25rem,5vw,4rem)]">
      <div className="shell flex flex-wrap items-end justify-between gap-x-10 gap-y-3">
        <h2>{t.rooms.title}</h2>
        <div className="flex items-center gap-2 font-semibold">
          <MousePointerClick size={20} aria-hidden className="shrink-0 text-red" />
          <span className="hidden xl:inline">{t.rooms.hint}</span>
          <span className="xl:hidden">{t.rooms.hintTouch}</span>
        </div>
      </div>

      {/* desktop: six columns above the six rooms, a plus opens one to the right */}
      <div ref={cols} className="shell mt-6 hidden text-[min(1rem,1.25vw)] xl:block">
        <div className="relative border-y-2 border-red/15">
          {/* unseen copy: keeps the row as tall as its longest text, whatever the font size */}
          <div aria-hidden className="invisible grid grid-cols-6">
            {ROOM_IDS.map((id) => <div key={id}><Column id={id} state="rest" /></div>)}
          </div>
          <div className="absolute inset-0 flex" style={{ ["--open-grow" as string]: 6.8 }}>
            {ROOM_IDS.map((id, i) => {
              const on = room === id;
              return (
                <div key={id} data-open={on} className={cn("room-col relative overflow-hidden", i > 0 && "border-l-2 border-red/15", on ? "bg-mist" : "hover:bg-mist/60")}>
                  <button
                    aria-expanded={on}
                    aria-controls={`room-${id}`}
                    onClick={() => toggle(id)}
                    onPointerEnter={() => { setOver(id); house.current?.light(id); }}
                    onPointerLeave={() => { setOver(null); house.current?.light(null); }}
                    className={cn("absolute inset-y-0 left-0 z-10 text-left focus-visible:!-outline-offset-4", on ? "w-[11em]" : "w-full")}
                  >
                    <Column id={id} state={on ? "open" : room ? "shut" : "rest"} />
                  </button>
                  <div id={`room-${id}`} inert={!on} className="room-body absolute inset-y-0 left-[11em] right-0">
                    <div className="flex h-full items-center gap-[1.75em] p-[1em] pl-0">
                      <div className="flex h-full w-[36%] flex-col justify-between gap-[0.75em]">
                        <div className="leading-snug">{t.rooms.list[id].pitch}</div>
                        <Book className="self-start" />
                      </div>
                      <Treatments id={id} className="flex-1" />
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* 1024, tablets and phones: a list that slides right into the open room, the house stays in view below */}
      <div ref={list} id="rooms-list" className="relative mt-4 grid overflow-hidden xl:hidden">
        <ul className={cn("shell grid auto-rows-fr transition-transform duration-500 ease-soft [grid-area:1/1]", room && "-translate-x-full")} inert={!!room}>
          {ROOM_IDS.map((id) => (
            <li key={id} className="border-t-2 border-red/15 last:border-b-2">
              <button onClick={() => choose(id)} aria-expanded={false} className="flex size-full min-h-11 items-center gap-3 text-left focus-visible:!-outline-offset-4">
                <span className="flex-1 font-display text-[1.35rem] font-bold leading-none tracking-[-0.01em] text-red">{t.rooms.list[id].name}</span>
                <span className="text-[0.98rem]">{fromPrice(id)}</span>
                <span className="grid size-[1.9rem] place-items-center rounded-full bg-red text-white"><Plus aria-hidden size={17} strokeWidth={2.5} /></span>
              </button>
            </li>
          ))}
        </ul>
        {ROOM_IDS.map((id) => {
          const r = t.rooms.list[id], on = room === id;
          return (
            <div
              key={id}
              inert={!on}
              className={cn(
                "shell flex flex-col justify-between gap-2.5 bg-mist py-3 transition-[transform,visibility] duration-500 ease-soft [grid-area:1/1] md:grid md:grid-cols-[1fr_1.25fr] md:grid-rows-[auto_auto_1fr] md:gap-x-[6vw] md:py-5",
                !on && "invisible translate-x-full",
              )}
            >
              <div className="flex items-center gap-3">
                <button onClick={() => choose(null)} aria-label={t.rooms.back} className="-ml-1 grid size-11 shrink-0 place-items-center rounded-full bg-red text-white focus-visible:rounded-full"><ChevronLeft size={22} aria-hidden /></button>
                <h3 className="flex-1 text-[1.55rem] font-bold leading-none tracking-[-0.01em] text-red">{r.name}</h3>
                <span className="whitespace-nowrap">{fromPrice(id)}</span>
              </div>
              <div className="leading-snug">{r.pitch}</div>
              <Treatments id={id} className="md:col-start-2 md:row-span-3 md:row-start-1 md:self-center" />
              <Book className="max-md:w-full md:self-end md:justify-self-start" />
            </div>
          );
        })}
      </div>

      <div
        ref={wrap}
        className={cn(
          "relative h-[clamp(16rem,calc(100svh-var(--header)-var(--bar)-21rem),76vw)] overflow-clip bg-[linear-gradient(#e6f1ef,#cfe6e2)] lg:h-[clamp(20rem,calc(100svh-var(--header)-21rem),62vw)] xl:h-[clamp(17rem,27vw,33rem)]",
          failed && "hidden",
        )}
        onPointerMove={(e) => {
          if (e.pointerType !== "mouse") return;
          const id = house.current?.pointer(...at(e)) ?? null;
          if (id !== over) setOver(id);
        }}
        onPointerLeave={() => { house.current?.leave(); setOver(null); }}
        onClick={(e) => {
          const id = house.current?.click(...at(e));
          if (id) toggle(id);
        }}
      >
        <canvas ref={canvas} aria-hidden className={cn("absolute inset-0 size-full transition-opacity duration-700", progress > 0 ? "opacity-100" : "opacity-0")} />
        {progress < 1 && (
          <span aria-hidden className="absolute bottom-0 left-0 h-1 bg-red transition-[width] duration-300" style={{ width: `${Math.max(6, progress * 100)}%` }} />
        )}
        {ROOM_IDS.map((id) => (
          <button
            key={id}
            ref={(el) => { spots.current[id] = el; }}
            aria-label={`${t.rooms.open}: ${t.rooms.list[id].name}`}
            onClick={(e) => { e.stopPropagation(); toggle(id); }}
            className={cn(
              // sizes in px on purpose: a name must never cover the room it names
              "absolute left-0 top-0 flex h-[24px] items-center gap-[3px] whitespace-nowrap rounded-full bg-white pl-[9px] pr-[5px] text-[12px] font-semibold leading-none text-red transition-[opacity,box-shadow] duration-300 focus-visible:rounded-full md:h-[28px] md:pl-[11px] md:pr-[7px] md:text-[13px] xl:h-[34px] xl:gap-[5px] xl:pl-[14px] xl:pr-[8px] xl:text-[15px]",
              over === id ? "shadow-[0_0_0_2px_var(--color-red),0_4px_16px_rgb(43_40_41/0.35)]" : "shadow-[0_2px_10px_rgb(43_40_41/0.3)]",
              (room || progress < 1) && "pointer-events-none opacity-0",
            )}
            tabIndex={room ? -1 : 0}
          >
            {t.rooms.list[id].short}
            <span className="relative grid size-[15px] place-items-center xl:size-[20px]">
              {over !== id && <span aria-hidden className="beacon absolute inset-0 hidden rounded-full xl:block" />}
              <Plus aria-hidden className="size-[13px] xl:size-[17px]" strokeWidth={2.75} />
            </span>
          </button>
        ))}
        <button
          onClick={(e) => { e.stopPropagation(); choose(null); }}
          className={cn("btn absolute bottom-3 right-3 !min-h-10 text-[0.92rem] transition-opacity duration-300 hover:!translate-y-0 md:bottom-5 md:right-[clamp(1.25rem,4vw,4.5rem)] xl:!min-h-11 xl:text-[1rem]", !room && "pointer-events-none opacity-0")}
          tabIndex={room ? 0 : -1}
          aria-hidden={!room}
        >
          {t.rooms.back}
        </button>
      </div>
    </section>
  );
}
