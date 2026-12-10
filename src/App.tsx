import { useEffect } from "react";
import { ArrowUpRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import logo from "@/assets/trectur-logo.png";

const OFFICIAL_URL = "https://horarios.trectur.com.br/?migrated=1";

const App = () => {
  useEffect(() => {
    // Cleanup failures must never prevent displaying the permanent notice.
    if ("serviceWorker" in navigator) {
      void navigator.serviceWorker.getRegistrations()
        .then((registrations) => Promise.allSettled(registrations.map((r) => r.unregister())))
        .catch(() => undefined);
    }
    if ("caches" in window) {
      void caches.keys()
        .then((keys) => Promise.allSettled(keys.map((key) => caches.delete(key))))
        .catch(() => undefined);
    }
  }, []);

  return (
    <main className="min-h-dvh flex items-center justify-center bg-background px-5 py-10 text-foreground">
      <div className="w-full max-w-xl space-y-7">
        <img src={logo} alt="Trectur" className="mx-auto h-24 w-24 rounded-full object-contain" />
        <h1 className="text-center text-2xl font-bold leading-snug">
          O aplicativo Trectur foi atualizado!
        </h1>
        <p className="text-base leading-relaxed sm:text-lg">
          Esta versão antiga foi desativada. Para continuar consultando os horários atualizados, siga os passos abaixo:
        </p>
        <ol className="list-decimal space-y-5 pl-7 text-lg font-medium leading-relaxed marker:font-bold marker:text-primary">
          <li className="pl-2">Desinstale este aplicativo antigo do seu celular.</li>
          <li className="pl-2">Abra o navegador (Chrome ou Safari) e acesse horarios.trectur.com.br (ou www.trectur.com.br → Horário e Linhas).</li>
          <li className="pl-2">Toque em "Instalar App" para instalar a nova versão no seu celular.</li>
        </ol>
        <Button asChild size="lg" className="h-auto min-h-14 w-full gap-2 whitespace-normal px-4 py-4 text-base font-bold">
          <a href={OFFICIAL_URL} target="_blank" rel="noopener noreferrer">
            <span className="min-w-0 break-words">Acessar horarios.trectur.com.br</span>
            <ArrowUpRight className="shrink-0" aria-hidden="true" />
          </a>
        </Button>
      </div>
    </main>
  );
};

export default App;
