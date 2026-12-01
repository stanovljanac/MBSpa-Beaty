"use client";
import { useEffect, useRef, useState } from "react";
import { MapPin, Phone } from "lucide-react";
import type { FloatKind, Pool } from "@/three/pool";
import { t } from "@/lib/content";
import { ADDRESS, hh, MAPS, openState, TEL } from "@/lib/site";
import { cn } from "@/lib/utils";
import { goToRoom } from "./rooms";

const KINDS: FloatKind[] = ["massage", "face", "pool", "nails"];

export function Hero() {
  const canvas = useRef<HTMLCanvasElement>(null);
  const wrap = useRef<HTMLDivElement>(null);
  const tags = useRef<(HTMLButtonElement | null)[]>([]);
  const pool = useRef<Pool | null>(null);
  const [live, setLive] = useState(false);
  const [failed, setFailed] = useState(false);
  const [state, setState] = useState<ReturnType<typeof openState> | null>(null);

  useEffect(() => {
    const f = () => setState(openState());
    f();
    const i = setInterval(f, 60_000);
    return () => clearInterval(i);
  }, []);

  useEffect(() => {
    let dead = false, p: Pool | null = null;
    let io: IntersectionObserver | undefined, ro: ResizeObserver | undefined;
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const family = getComputedStyle(document.documentElement).getPropertyValue("--font-ysabeau") || "sans-serif";
    (async () => {
      await document.fonts.load(`800 100px ${family}`, t.hero.lines.join("")).catch(() => {});
      const { Pool } = await import("@/three/pool");
      if (dead || !canvas.current || !wrap.current) return;
      try {
        p = new Pool(canvas.current, { lines: t.hero.lines, family }, calm, (boxes) =>
          boxes.forEach((b, i) => {
            const el = tags.current[i];
            if (!el) return;
            el.style.transform = `translate(${b.x}px, ${b.y}px)`;
            el.style.width = `${b.w}px`;
            el.style.height = `${b.h}px`;
          }),
        );
      } catch {
        setFailed(true);
        return;
      }
      pool.current = p;
      const size = () => {
        if (!wrap.current) return;
        const head = document.querySelector("header")?.offsetHeight ?? 72;
        const label = (tags.current[0]?.firstElementChild as HTMLElement | null)?.offsetHeight ?? 32;
        p?.resize(wrap.current.clientWidth, wrap.current.clientHeight, head + 8, label + 4);
      };
      size();
      ro = new ResizeObserver(size);
      ro.observe(wrap.current);
      io = new IntersectionObserver(([e]) => (e.isIntersecting ? p?.start() : p?.stop()));
      io.observe(wrap.current);
      setLive(true);
    })();
    return () => {
      dead = true;
      io?.disconnect();
      ro?.disconnect();
      p?.dispose();
      pool.current = null;
    };
  }, []);

  const local = (e: React.PointerEvent) => {
    const r = wrap.current!.getBoundingClientRect();
    return [e.clientX - r.left, e.clientY - r.top] as const;
  };

  // press and drag an object inside its own patch of water, or tap it to open that room
  const drag = useRef<{ i: number; x: number; y: number; moved: boolean } | null>(null);

  const status = state && `${state.open ? t.hero.openUntil : state.tomorrow ? t.hero.opensTomorrow : t.hero.opensAt} ${hh(state.at)}`;

  return (
    <section id="top" className="flex min-h-[calc(100svh-var(--bar))] flex-col">
      <div
        ref={wrap}
        className="relative min-h-[max(560px,calc(100svh-var(--bar)-6.2rem))] flex-1 overflow-clip bg-water sm:min-h-[560px] lg:min-h-[440px]"
        onPointerMove={(e) => pool.current?.move(...local(e))}
        onPointerDown={(e) => pool.current?.touch(...local(e), 0.14, 0.05)}
      >
        <h1 className={cn(failed ? "absolute left-[4vw] top-24 text-[clamp(4rem,13vw,11rem)] font-extrabold leading-[0.83] text-red" : "sr-only")}>
          {t.hero.lines.map((l) => <span key={l} className="block">{l} </span>)}
        </h1>
        <canvas ref={canvas} aria-hidden className={cn("absolute inset-0 size-full transition-opacity duration-700", live ? "opacity-100" : "opacity-0")} />
        {KINDS.map((k, i) => (
          <button
            key={k}
            ref={(el) => { tags.current[i] = el; }}
            className={cn("group absolute left-0 top-0 touch-pan-y rounded-full transition-opacity duration-700", live ? "opacity-100" : "pointer-events-none opacity-0", failed && "hidden")}
            onClick={() => {
              const moved = drag.current?.moved;
              drag.current = null;
              if (moved) return;
              pool.current?.nudge(i);
              goToRoom(k);
            }}
            onPointerEnter={(e) => e.pointerType === "mouse" && pool.current?.hover(i, true)}
            onPointerLeave={() => pool.current?.hover(i, false)}
            onFocus={() => pool.current?.hover(i, true)}
            onBlur={() => pool.current?.hover(i, false)}
            onPointerDown={(e) => {
              e.stopPropagation();
              e.currentTarget.setPointerCapture(e.pointerId);
              drag.current = { i, x: e.clientX, y: e.clientY, moved: false };
              pool.current?.grab(i, ...local(e));
            }}
            onPointerMove={(e) => {
              const d = drag.current;
              if (!d || d.i !== i || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
              if (Math.hypot(e.clientX - d.x, e.clientY - d.y) > 6) d.moved = true;
              if (d.moved) pool.current?.drag(i, ...local(e));
            }}
            onPointerUp={() => pool.current?.release(i)}
            onPointerCancel={() => { pool.current?.release(i); drag.current = null; }}
          >
            <span className="absolute left-1/2 top-full mt-0.5 -translate-x-1/2 whitespace-nowrap rounded-full bg-white px-3 py-0.5 text-[min(0.95rem,4vw)] font-semibold leading-[1.4] text-ink transition-shadow duration-300 group-hover:shadow-[0_4px_16px_rgb(43_40_41/0.25)] sm:px-3.5 sm:py-1">
              {t.cover[k]}
            </span>
          </button>
        ))}
      </div>

      {/* the pool's edge carries what people come for: 2 by 2 up to 1279, one row above */}
      <div className="relative z-10 bg-white shadow-[0_-10px_30px_rgb(43_40_41/0.14)]">
        <div className="shell grid gap-x-10 gap-y-5 py-6 sm:grid-flow-col sm:grid-cols-2 sm:grid-rows-[auto_auto] xl:grid-flow-row xl:grid-cols-[1.4fr_1fr_1.2fr_auto] xl:grid-rows-1 xl:items-center">
          <p className="max-w-[34ch] text-lg font-medium leading-snug">{t.hero.pitch}</p>
          <div className="sm:self-center">
            <div className="min-h-6 font-semibold">{status ?? " "}</div>
            <a href="#hours" className="link">{t.hero.hoursLink}</a>
          </div>
          <div>
            <a href={MAPS} target="_blank" rel="noreferrer" className="link inline-flex items-start gap-1.5 font-semibold">
              <MapPin size={18} aria-hidden className="mt-1 shrink-0" />{ADDRESS}
            </a>
          </div>
          <a href={TEL} className="btn justify-self-start sm:self-center"><Phone size={17} aria-hidden />{t.cta.call}</a>
        </div>
      </div>
    </section>
  );
}
