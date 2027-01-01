# AcceptIQ frontend

The frontend is a React and TypeScript single-page application built with Vite.
The repository root defines npm workspaces for this package and the evidence SDK.

## Local development

From the repository root, install dependencies and start the frontend:

```powershell
npm ci
npm run dev --workspace frontend
```

The dev server listens on `http://127.0.0.1:8000`. It proxies `/api` requests to
`http://127.0.0.1:8001` by default. Set `VITE_API_PROXY_TARGET` when the local API
uses another address. Configure the API with the root `.env.example`; never put
credentials in frontend environment files.

## Checks

Run a read-only Biome check and the TypeScript production build from the root:

```powershell
npm exec --workspace frontend -- biome check ./
npm run build --workspace frontend
```

Run browser tests after starting the API and synthetic ShopFlow target:

```powershell
$env:PLAYWRIGHT_BASE_URL = 'http://127.0.0.1:8000'
npm run test --workspace frontend
```

See [the testing guide](../docs/TESTING.md) for disposable test data and the
complete local verification setup.
