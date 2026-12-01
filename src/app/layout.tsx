import type { Metadata, Viewport } from "next";
import { Hanken_Grotesk, Ysabeau } from "next/font/google";
import "./globals.css";

const ysabeau = Ysabeau({ subsets: ["latin", "latin-ext"], variable: "--font-ysabeau", display: "swap" });
const hanken = Hanken_Grotesk({ subsets: ["latin", "latin-ext"], variable: "--font-hanken", display: "swap" });

export const metadata: Metadata = {
  title: "MB Spa & Beauty",
  description: "Pool, sauna, massage, face and nail care under one roof. Call to reserve. Demo website.",
  robots: { index: false }, // fictional business, portfolio demo
};
export const viewport: Viewport = { themeColor: "#9dd0c8" };

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${ysabeau.variable} ${hanken.variable}`}>
      <body>{children}</body>
    </html>
  );
}
