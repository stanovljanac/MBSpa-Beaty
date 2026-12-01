/**
 * Demo data. Swap these for a real client.
 * There is no phone yet: every call button dials a bare +1, so a tap can never reach a real person.
 */
export const NAME = "MB Spa & Beauty";
export const PHONE = "+1 (---) ----";
export const TEL = "tel:+1";
export const ADDRESS = "Spa Address 7, City, State ZIP";
export const PLACE = { lng: -73.98785, lat: 40.74235 }; // fictional: the middle of a public park
export const MAPS = `https://www.google.com/maps/search/?api=1&query=${PLACE.lat},${PLACE.lng}`;
export const DIRECTIONS = `https://www.google.com/maps/dir/?api=1&destination=${PLACE.lat},${PLACE.lng}`;
export const SOCIALS = {
  instagram: "https://www.instagram.com/instagram/",
  facebook: "https://www.facebook.com/facebook/",
};

/** Index = JS weekday (0 is Sunday). */
export const HOURS: [number, number][] = [
  [10, 18], [9, 21], [9, 21], [9, 21], [9, 21], [9, 21], [9, 20],
];

export function openState(d = new Date()) {
  const day = d.getDay(), time = d.getHours() + d.getMinutes() / 60;
  const [from, to] = HOURS[day];
  if (time >= from && time < to) return { open: true, at: to, day, tomorrow: false };
  if (time < from) return { open: false, at: from, day, tomorrow: false };
  return { open: false, at: HOURS[(day + 1) % 7][0], day, tomorrow: true };
}
export const hh = (h: number) => `${String(h).padStart(2, "0")}:00`;
