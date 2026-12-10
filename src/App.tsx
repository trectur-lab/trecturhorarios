import { useEffect } from "react";
import { ArrowUpRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import logo from "@/assets/trectur-logo.png";

const OFFICIAL_URL = "https://horarios.trectur.com.br/?migrated=1";

const App = () => {
  useEffect(() => {
    // Cleanup failures must never prevent migration to the official server.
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
    const timer = window.setTimeout(() => window.location.replace(OFFICIAL_URL), 1200);
    return () => window.clearTimeout(timer);
  }, []);

  return (
    <main className="min-h-dvh flex items-center justify-center bg-background px-6 py-12 text-foreground">
      <div className="w-full max-w-xl space-y-8 text-center">
        <img src={logo} alt="Trectur" className="mx-auto h-24 w-24 rounded-full object-contain" />
        <p className="text-xl font-semibold leading-relaxed sm:text-2xl" role="status">
          O Trectur mudou de endereço — Você está acessando a versão antiga. Redirecionando para o novo servidor oficial...
        </p>
        <Button asChild size="lg" className="max-w-full">
          <a href={OFFICIAL_URL}>Abrir novo aplicativo<ArrowUpRight aria-hidden="true" /></a>
        </Button>
        <p className="text-sm leading-relaxed text-muted-foreground">
          Ao abrir o novo endereço, toque em Instalar App (ou Adicionar à Tela de Início) para atualizar o ícone no seu celular.
        </p>
      </div>
    </main>
  );
};

export default App;
