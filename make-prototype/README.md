# Scheme Navigator — Figma Make prototype

The React/Vite prototype runs alongside the repository’s existing Streamlit app. It uses its own client-side catalogue and assessment logic; it does not call the Python rules engine or share state with Streamlit. Make previews this prototype by default.

From this directory, with Node 22 and pnpm 10:

```sh
pnpm install --frozen-lockfile
pnpm dev
pnpm exec tsc --noEmit
pnpm build
```

For the original app and its tests, use the [root README](../README.md).
