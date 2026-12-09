// Service worker minimal : aucune mise en cache.
// La démonstration a toujours besoin du réseau ; chaque requête part telle quelle.
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));
