import { t } from "@/lib/content";
import { ADDRESS, MAPS, PHONE, TEL } from "@/lib/site";
import { Logo } from "./logo";
import { Socials } from "./socials";

export function Footer() {
  return (
    <footer className="on-dark bg-red pb-(--bar) text-white">
      <div className="shell grid gap-8 py-11 md:grid-cols-[1fr_auto] md:items-center">
        <div>
          <Logo />
          <div className="mt-4">
            <a className="underline underline-offset-4" href={MAPS} target="_blank" rel="noreferrer">{ADDRESS}</a>
            <br />
            <a className="underline underline-offset-4" href={TEL}>{PHONE}</a>
          </div>
        </div>
        <div className="md:text-right">
          <Socials tone="white" className="md:justify-end" />
          <div className="mt-4 text-[0.95rem]">
            {t.footer.demo} <a className="underline underline-offset-4" href="https://mihailobuilds.com">mihailobuilds.com</a>
          </div>
        </div>
      </div>
    </footer>
  );
}
