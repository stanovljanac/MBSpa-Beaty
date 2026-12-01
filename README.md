# MB Spa & Beauty, demo website

Fictional spa and beauty salon. Portfolio demo for mihailobuilds.com.

    npm install
    npm run dev      # local
    npm run build    # static site in ./out, deploy anywhere

Next.js 16 (static export), Tailwind 4, three.js, Motion, MapLibre.

## Where things are

- `src/lib/site.ts`: name, phone, address, map pin, social links, opening hours
- `src/lib/content.ts`: all text, treatments, placeholder prices
- `src/lib/palette.ts` and `src/app/globals.css`: the colours
- `src/three/pool.ts`: cover water, mosaic headline, floating objects
- `src/three/house.ts`: the 3D house viewer
- `scripts/house/`: Blender sources of the house, the cover objects and the salon picture

## Contact section versions

`?visit=new` (default) shows the map in a red arch, `?visit=old` the map beside a blue panel. The small switch above the section does the same. When one is chosen, remove the other and the switch in `src/components/visit.tsx`.

## Layout

Breakpoints are in px, so a layout belongs to a screen size even when the reader's browser uses a larger font. Check pages at both 16px and 20px base font.

- 1280 and up: six columns above one long house
- below 1280: a list above a two-floor house
- 1024 and up: section links in the header; below that, in the tab bar at the bottom

## Rebuilding the 3D

Models are built and lit in Blender (Python module `bpy` 4.5) and the path-traced light is baked into one texture per room.

    set PY, SPA_ASSETS (CC0 downloads) and SPA_OUT (work folder)
    cd scripts/house
    bash run_all.sh "massage sauna pool face nails lounge terrace" "face nails pool massage" yes
    cd ../.. && node scripts/house/pack.mjs <SPA_OUT>

## Demo data

Phone, address, prices and reviews are placeholders. Every call button dials a bare `+1`, so it reaches nobody. There is no booking system.

## Licences

- 3D: own models plus CC0 furniture, plants and textures (Poly Haven) and CC0 base meshes (Blender Studio)
- Components adapted from 21st.dev: Infinite Slider (Motion Primitives, MIT), Number Flow (MIT)
- Map tiles: OpenFreeMap (free, commercial use allowed). Data © OpenStreetMap contributors, ODbL. The credit in the map corner must stay
- Gallery photos: Unsplash licence, no credit required
