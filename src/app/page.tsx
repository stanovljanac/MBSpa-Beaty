import { Header } from "@/components/header";
import { Hero } from "@/components/hero";
import { Rooms } from "@/components/rooms";
import { Why } from "@/components/why";
import { Inside } from "@/components/inside";
import { Visit } from "@/components/visit";
import { Footer } from "@/components/footer";

export default function Page() {
  return (
    <>
      <Header />
      <main>
        <Hero />
        <Rooms />
        <Inside />
        <Why />
        <Visit />
      </main>
      <Footer />
    </>
  );
}
