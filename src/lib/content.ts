export const ROOM_IDS = ["pool", "sauna", "massage", "face", "nails", "lounge"] as const;
export type RoomId = (typeof ROOM_IDS)[number];
export type Item = { name: string; min: number; price: number };
export type Room = { name: string; short: string; pitch: string; items: Item[] };

const item = (name: string, min: number, price: number): Item => ({ name, min, price });

/** All prices are invented for the demo until a real client sets them. */
export const money = (n: number) => `$${n}`;
export const fromPrice = (id: RoomId) => `from ${money(Math.min(...t.rooms.list[id].items.map((i) => i.price)))}`;

export const t = {
  nav: { label: "Sections", rooms: "Treatments", why: "Why us", inside: "Inside", visit: "Visit" },
  cta: { call: "Call to Reserve", book: "Book a Room", directions: "Get Directions" },
  hero: {
    lines: ["Slow", "down,", "glow up"],
    pitch: "Pool, sauna, massage, face and nail care under one roof.",
    openUntil: "Open today until",
    opensAt: "Closed now, opens at",
    opensTomorrow: "Closed now, opens tomorrow at",
    hoursLink: "All opening hours",
  },
  cover: { massage: "Massage", face: "Face", pool: "Pool", nails: "Nails" },
  rooms: {
    title: "Six rooms. Book the one you need.",
    hint: "Click a room in the house, or a plus",
    hintTouch: "Tap a room in the house, or a plus",
    min: "min",
    back: "Show the whole house",
    close: "Close",
    open: "Open",
    list: {
      pool: {
        name: "Thermal pool", short: "Pool",
        pitch: "Warm water at 36 °C. Your shoulders drop within ten minutes.",
        items: [item("Pool and sauna pass", 120, 55), item("Salt scrub and soak", 90, 110), item("The whole pool for two", 60, 180)],
      },
      sauna: {
        name: "Sauna", short: "Sauna",
        pitch: "Dry heat at 85 °C, then the cold bucket. You will sleep tonight.",
        items: [item("Guided birch infusion", 45, 45), item("Sauna, ice and honey scrub", 75, 85), item("Private sauna, up to four", 90, 160)],
      },
      massage: {
        name: "Massage", short: "Massage",
        pitch: "Tell us where it hurts. We start there and take our time.",
        items: [item("Deep back and neck", 45, 75), item("Full body, warm oil", 75, 115), item("Hot stones", 90, 140)],
      },
      face: {
        name: "Face", short: "Face",
        pitch: "A skin check first, then only what your skin asks for.",
        items: [item("Deep cleanse", 60, 90), item("Clay mask and lift", 75, 120), item("Glow before an event", 45, 80)],
      },
      nails: {
        name: "Hands and feet", short: "Nails",
        pitch: "Sterile tools, opened in front of you. Colour that stays three weeks.",
        items: [item("Gel manicure", 60, 50), item("Spa pedicure", 75, 65), item("Hands and feet together", 120, 105)],
      },
      lounge: {
        name: "Quiet lounge", short: "Lounge",
        pitch: "Tea, soft sofas and no phones. Best shared.",
        items: [item("Day for two with massage", 180, 260), item("Friends’ day, from four", 240, 420), item("Gift voucher", 0, 100)],
      },
    } as Record<RoomId, Room>,
  },
  why: {
    title: "The usual visit, and ours",
    left: "A usual visit",
    right: "At MB",
    rows: [
      ["A full waiting room", "Your room is ready when you arrive"],
      ["The hour starts at the door", "The hour starts when you lie down"],
      ["A new therapist every time", "The same therapist, every visit"],
      ["Pool and sauna cost extra", "An hour of pool and sauna included"],
      ["Extras you find at the till", "Every price agreed before we start"],
    ],
  },
  inside: {
    title: "Inside the house",
    rating: "average from 312 guest reviews",
    captions: [
      "Thermal pool", "Herbal massage", "Sauna", "Clay mask", "Manicure", "Bath ritual",
      "Hot stones", "Facial", "Outdoor pool", "Herbal tea", "Deep back massage", "Green clay",
    ],
    /** What each photo shows. The caption already names the treatment, so these never repeat it. */
    alts: [
      "Guest floating in pale blue water, hands resting on the face",
      "Two warm cloth pouches pressed into a guest’s shoulders",
      "Wooden benches and a stove full of rocks under soft light",
      "Brown paste brushed across a guest’s forehead",
      "Nails being shaped one finger at a time",
      "Lavender, a candle and a rolled towel on a wooden tray",
      "Bowl of smooth grey rocks in a dim wooden room",
      "Soft brush held just above the skin",
      "Guest leaning on the stone edge under the trees",
      "White teapot and a small cup on a round tray",
      "Palm pressing slowly along the spine",
      "Small bowl of green paste beside a brush and leaves",
    ],
    quotes: [
      ["I came in with a stiff neck and left two hours later with no idea what time it was.", "Jelena M."],
      ["Quiet, warm and spotless. Nobody rushed us once.", "Marko and Ana"],
      ["They told me the price before they started. I’ve called every month since.", "Ivana P."],
    ],
  },
  visit: {
    title: "Come as you are. Towels are on us.",
    hours: "Opening hours",
    today: "today",
    follow: "Follow us",
    order: [["Monday–Friday", 1, 5], ["Saturday", 6, 6], ["Sunday", 0, 0]] as [string, number, number][],
    facts: [
      ["Parking", "Free places behind the house"],
      ["Bring", "Only yourself. Robe, slippers and towels are waiting"],
      ["Plans change", "Call us up to 12 hours before, free of charge"],
    ],
    pin: "Open in Google Maps",
    mapLabel: "Map showing MB Spa & Beauty",
    offline: "The map could not load. The address opens in Google Maps.",
  },
  footer: { demo: "MB Spa & Beauty is a demo. Website by" },
};

export const GALLERY = [
  "float", "herbal", "sauna", "mask", "nails", "bathtray",
  "stones", "brush", "pool", "tea", "back", "clay",
];
