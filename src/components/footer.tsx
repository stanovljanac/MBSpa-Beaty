import { t } from "@/lib/content";
import { Logo } from "./logo";
import { Socials } from "./socials";

export function Footer() {
  return (
    <footer className="on-dark bg-red pb-(--bar) text-white">
      <div className="shell flex flex-wrap items-center justify-between gap-x-10 gap-y-6 py-11">
        <div>
          <Logo />
          <div className="mt-3 text-[0.95rem]">
            {t.footer.credit} <a className="underline underline-offset-4" href="https://mihailobuilds.com">mihailobuilds.com</a>
          </div>
        </div>
        <Socials tone="white" />
      </div>
    </footer>
  );
}
