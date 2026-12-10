# Architecture

- Render the permanent retirement notice for every pathname without automatic navigation or retired screen imports, so old URLs never expose outdated schedules or require authentication.
- Serve the migration kill-switch directly from public/sw.js without a PWA-generation plugin, so returning installed apps receive the replacement at the same worker URL.