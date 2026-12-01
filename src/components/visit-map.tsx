"use client";
/**
 * Map approach follows mapcn (MapLibre markers, MIT),
 * https://21st.dev/@mapcn/components/mapcn-marker-label
 * Tiles: OpenFreeMap (commercial use allowed), data © OpenStreetMap contributors.
 * The attribution in the corner is required, keep it.
 */
import { useEffect, useRef, useState } from "react";
import type { Map as MLMap } from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import { t } from "@/lib/content";
import { C } from "@/lib/palette";
import { MAPS, PLACE } from "@/lib/site";
import { cn } from "@/lib/utils";

export type MapTone = { land: string; building: string; park: string; rail: string; water: string };
/** Greens and blues, next to the blue panel. */
export const COOL: MapTone = { land: "#EDF3F1", building: "#DCE7E4", park: "#D3E7DF", rail: "#C3D5D1", water: C.water };
/** Plaster tones, inside the red arch. */
export const PLASTER: MapTone = { land: "#F3EFED", building: "#E5DDDB", park: "#DFE6DC", rail: "#D8CCCA", water: "#CFDCDA" };

function repaint(map: MLMap, tone: MapTone) {
  for (const l of map.getStyle().layers) {
    const id = l.id;
    try {
      if (l.type === "background") map.setPaintProperty(id, "background-color", tone.land);
      else if (l.type === "fill") {
        const c = /water/.test(id) ? tone.water : /park|wood|grass|green|land/.test(id) ? tone.park : /building/.test(id) ? tone.building : null;
        if (c) map.setPaintProperty(id, "fill-color", c);
      } else if (l.type === "line") {
        map.setPaintProperty(id, "line-color", /water/.test(id) ? tone.water : /rail/.test(id) ? tone.rail : "#FFFFFF");
      } else if (l.type === "symbol") {
        // a fictional address: street and place names are left out
        map.setLayoutProperty(id, "visibility", "none");
      }
    } catch { /* some layers use data-driven styles we leave alone */ }
  }
}

const PIN = `<svg width="60" height="74" viewBox="0 0 60 74" aria-hidden="true"><path d="M30 3c15 0 26 11 26 26 0 18-18 33-26 42C22 62 4 47 4 29 4 14 15 3 30 3Z" fill="${C.red}" stroke="#fff" stroke-width="3"/><g fill="none" stroke="#fff" stroke-width="3.400" stroke-linecap="round" stroke-linejoin="round" transform="translate(9.500 8)"><path d="M7 31V9l7.600 12 7.600-12v22"/><path d="M22.200 9h4.500a5.200 5.200 0 0 1 0 10.400h-4.500 5.300a5.800 5.800 0 0 1 0 11.600h-5.300"/></g></svg>`;

export function VisitMap({ tone, zoomAt, className }: { tone: MapTone; zoomAt: "top-right" | "bottom-left"; className?: string }) {
  const [failed, setFailed] = useState(false);
  const holder = useRef<HTMLDivElement>(null);

  useEffect(() => {
    let dead = false, m: MLMap | null = null, fail: ReturnType<typeof setTimeout> | undefined;
    const near = new IntersectionObserver(async ([e]) => {
      if (!e.isIntersecting) return;
      near.disconnect();
      try {
        const ml = await import("maplibre-gl");
        if (dead || !holder.current) return;
        ml.setWorkerUrl(new URL("/maplibre/maplibre-gl-worker.mjs", location.href).href);
        m = new ml.Map({
          container: holder.current, style: "https://tiles.openfreemap.org/styles/positron",
          center: [PLACE.lng, PLACE.lat], zoom: 14.6, cooperativeGestures: true, attributionControl: { compact: false },
        });
        m.addControl(new ml.NavigationControl({ showCompass: false }), zoomAt);
        const pin = document.createElement("a");
        pin.href = MAPS;
        pin.target = "_blank";
        pin.rel = "noreferrer";
        pin.setAttribute("aria-label", t.visit.pin);
        pin.className = "group/pin block cursor-pointer";
        pin.innerHTML = `<span class="block origin-bottom transition-transform duration-300 ease-soft group-hover/pin:scale-110">${PIN}</span><span class="absolute bottom-full left-1/2 mb-1 -translate-x-1/2 whitespace-nowrap rounded-full bg-white px-3.5 py-1 text-[0.95rem] font-semibold text-ink shadow-[0_3px_14px_rgb(43_40_41/0.18)]">${t.visit.pin}</span>`;
        new ml.Marker({ element: pin, anchor: "bottom" }).setLngLat([PLACE.lng, PLACE.lat]).addTo(m);
        fail = setTimeout(() => !dead && setFailed(true), 12_000);
        m.on("load", () => {
          clearTimeout(fail);
          if (dead || !m) return;
          setFailed(false);
          repaint(m, tone);
        });
      } catch {
        setFailed(true);
      }
    }, { rootMargin: "500px" });
    near.observe(holder.current!);
    return () => {
      dead = true;
      clearTimeout(fail);
      near.disconnect();
      m?.remove();
    };
  }, [tone, zoomAt]);

  return (
    <div className={cn("relative", className)}>
      <div ref={holder} role="region" aria-label={t.visit.mapLabel} className="!absolute inset-0" style={{ background: tone.land }} />
      {failed && <div className="absolute inset-0 grid place-items-center p-10 text-center">{t.visit.offline}</div>}
    </div>
  );
}
