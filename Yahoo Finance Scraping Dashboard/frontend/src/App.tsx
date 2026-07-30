import { useState, useEffect } from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { TickerListPage } from "./pages/TickerListPage";
import { TickerDetailPage } from "./pages/TickerDetailPage";

// Create a client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 2,
      refetchOnWindowFocus: false,
    },
  },
});

export function App() {
  const [selectedSymbol, setSelectedSymbol] = useState<string | null>(() => {
    // Optional: check URL hash for deep linking on load
    const hash = window.location.hash.replace("#/", "");
    return hash || null;
  });

  useEffect(() => {
    if (selectedSymbol) {
      window.location.hash = `#/${selectedSymbol}`;
      window.scrollTo({ top: 0, behavior: "smooth" });
    } else {
      window.location.hash = "";
    }
  }, [selectedSymbol]);

  useEffect(() => {
    const handleHashChange = () => {
      const hash = window.location.hash.replace("#/", "");
      setSelectedSymbol(hash || null);
    };
    window.addEventListener("hashchange", handleHashChange);
    return () => window.removeEventListener("hashchange", handleHashChange);
  }, []);

  return (
    <QueryClientProvider client={queryClient}>
      <div className="w-full min-h-screen bg-background text-foreground">
        {selectedSymbol ? (
          <TickerDetailPage
            symbol={selectedSymbol}
            onBack={() => {
              setSelectedSymbol(null);
            }}
          />
        ) : (
          <TickerListPage
            onSelectTicker={(sym) => {
              setSelectedSymbol(sym);
            }}
          />
        )}
      </div>
    </QueryClientProvider>
  );
}

export default App;
