# Architecture

- Render the migration screen for every pathname without importing the retired application screens, so old URLs migrate without authentication or backend dependencies.
- Serve the migration kill-switch directly from public/sw.js without a PWA-generation plugin, so returning installed apps receive the replacement at the same worker URL.