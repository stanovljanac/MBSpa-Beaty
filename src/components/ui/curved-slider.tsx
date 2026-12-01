"use client";
/**
 * Curved infinite slider.
 * Starts from Infinite Slider by Julien Thibeaut (Motion Primitives, MIT),
 * https://21st.dev/@ibelick/components/infinite-slider
 * Added: the strip bends around the viewer, it can be dragged
 * with momentum, and it slows under the pointer instead of restarting.
 */
import { useEffect, useRef } from "react";
import { cn } from "@/lib/utils";

type Props = {
  /** Called twice: the second copy closes the loop and is hidden from assistive tech. */
  children: (copy: number) => React.ReactNode[];
  gap?: number;
  speed?: number;
  speedOnHover?: number;
  className?: string;
  itemClassName?: string;
  label: string;
};

export function CurvedSlider({ children, gap = 16, speed = 46, speedOnHover = 12, className, itemClassName, label }: Props) {
  const root = useRef<HTMLDivElement>(null);
  const track = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = root.current!;
    const items = Array.from(track.current!.children) as HTMLElement[];
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    let w = 0, step = 0, off = 0, v = calm ? 0 : speed;
    let hover = false, drag = false, px = 0, fling = 0, raf = 0, last = 0, seen = false;

    const paint = () => {
      const loop = step * (items.length / 2);
      if (!loop) return;
      off = ((off % loop) + loop) % loop;
      items.forEach((it, i) => {
        let x = i * step - off;
        if (x < -step * 1.5) x += loop * 2;
        const k = (x + (step - gap) / 2 - w / 2) / (w / 2); // -1 left edge, 1 right edge
        const c = Math.max(-1.6, Math.min(1.6, k)) * (w < 700 ? 0.55 : 1);
        it.style.transform = `translate3d(${x}px,0,${c * c * 70}px) rotateY(${-c * 19}deg)`;
        it.style.visibility = x > w + step || x < -step * 1.4 ? "hidden" : "visible";
        it.style.setProperty("--shift", `${-c * 4}%`);
      });
    };
    const size = () => {
      w = el.clientWidth;
      step = items[0].offsetWidth + gap;
      paint();
    };
    const loop = (n: number) => {
      raf = requestAnimationFrame(loop);
      const dt = Math.min((n - last) / 1000, 0.05);
      last = n;
      if (!seen) return;
      if (!drag) {
        const goal = calm ? 0 : hover ? speedOnHover : speed;
        v += (goal - v) * (1 - Math.exp(-dt * 4));
        fling *= Math.exp(-dt * 3);
        off += (v + fling) * dt;
      }
      paint();
    };

    const ac = new AbortController();
    const on = <K extends keyof HTMLElementEventMap>(k: K, f: (e: HTMLElementEventMap[K]) => void) =>
      el.addEventListener(k, f, { signal: ac.signal });
    on("pointerdown", (e) => {
      if (e.button) return;
      drag = true;
      px = e.clientX;
      fling = 0;
      el.setPointerCapture(e.pointerId);
    });
    on("pointermove", (e) => {
      if (!drag) return;
      const d = px - e.clientX;
      px = e.clientX;
      off += d;
      fling = fling * 0.7 + d * 60 * 0.3;
    });
    on("pointerup", () => { drag = false; });
    on("pointercancel", () => { drag = false; });
    on("pointerenter", (e) => { hover = e.pointerType === "mouse"; });
    on("pointerleave", () => { hover = false; });
    on("focus", () => { hover = true; });
    on("blur", () => { hover = false; });
    on("keydown", (e) => {
      if (e.key === "ArrowRight") fling = step * 3;
      else if (e.key === "ArrowLeft") fling = -step * 3;
      else return;
      e.preventDefault();
    });

    const io = new IntersectionObserver(([x]) => { seen = x.isIntersecting; }, { rootMargin: "80px" });
    const ro = new ResizeObserver(size);
    io.observe(el);
    ro.observe(el);
    raf = requestAnimationFrame(loop);
    return () => {
      ac.abort();
      cancelAnimationFrame(raf);
      io.disconnect();
      ro.disconnect();
    };
  }, [gap, speed, speedOnHover]);

  return (
    <div
      ref={root} role="group" aria-label={label} tabIndex={0}
      className={cn("relative cursor-grab touch-pan-y select-none overflow-clip active:cursor-grabbing", className)}
      style={{ perspective: "1100px" }}
    >
      <div ref={track} className="relative h-full" style={{ transformStyle: "preserve-3d" }}>
        {[0, 1].map((copy) =>
          children(copy).map((c, i) => (
            <div key={`${copy}-${i}`} aria-hidden={copy === 1} className={cn("absolute left-0 top-1/2 will-change-transform", itemClassName)}>
              {c}
            </div>
          )),
        )}
      </div>
    </div>
  );
}
