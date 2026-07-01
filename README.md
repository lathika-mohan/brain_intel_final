This is a [Next.js](https://nextjs.org) project bootstrapped with [`create-next-app`](https://nextjs.org/docs/app/api-reference/cli/create-next-app).

## Getting Started

First, run the development server:

```bash
npm run dev
# or
yarn dev
# or
pnpm dev
# or
bun dev
```

Open [http://localhost:3000](http://localhost:3000) with your browser to see the result.

You can start editing the page by modifying `app/page.tsx`. The page auto-updates as you edit the file.

This project uses [`next/font`](https://nextjs.org/docs/app/building-your-application/optimizing/fonts) to automatically optimize and load [Geist](https://vercel.com/font), a new font family for Vercel.

## Learn More

To learn more about Next.js, take a look at the following resources:

- [Next.js Documentation](https://nextjs.org/docs) - learn about Next.js features and API.
- [Learn Next.js](https://nextjs.org/learn) - an interactive Next.js tutorial.

You can check out [the Next.js GitHub repository](https://github.com/vercel/next.js) - your feedback and contributions are welcome!

## Deploy on Vercel

The easiest way to deploy your Next.js app is to use the [Vercel Platform](https://vercel.com/new?utm_medium=default-template&filter=next.js&utm_source=create-next-app&utm_campaign=create-next-app-readme) from the creators of Next.js.

Check out our [Next.js deployment documentation](https://nextjs.org/docs/app/building-your-application/deploying) for more details.

## Phase 1 — Industrial Ontology Engineering

This repository now includes a local semantic blueprint for the industrial factory domain under `src/ontology/`.

### Ontology and validation files

- `src/ontology/base_ontology.ttl` — W3C Turtle OWL/RDF ontology using:
  - `iob:` → `http://iob.industrial.ai/ontology/`
  - `iobi:` → `http://iob.industrial.ai/instances/`
- `src/ontology/ontology_validator.py` — local RDF graph compiler and schema validation engine.
- `tests/test_contracts.py` — regression coverage for historical audit records (`maint-q3`, `oct-25`, `jan-26`).
- `docs/phase1_ontology_handoff.md` — backend, IoT, and frontend hand-off notes.

### Run Phase 1 verification

```bash
poetry install
poetry run python -m src.ontology.ontology_validator
poetry run pytest tests/
```

Phase 1 remains local-only and does not call Neo4j, execute Cypher, parse manuals, or add API/UI middleware.
