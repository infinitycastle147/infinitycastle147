<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
  <img alt="Case file: infinitycastle147. Investigating problems and building evidence-backed software." src="assets/banner-dark.svg" width="100%">
</picture>

</div>

## Hi, I'm Ashish

I build software the way an investigator works a case: find out what is actually wrong, state what I expect to see, run the smallest test that could prove me wrong, and keep the evidence next to the code. Most of my recent work is AI-powered products where "it seems to work" is not good enough.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/method-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/method-light.svg">
  <img alt="Method: observe, hypothesise, test, measure, ship, then iterate." src="assets/method-dark.svg" width="100%">
</picture>

## Featured case files

Each project below starts with a question, not a feature list.

| Case | The question | Method | Evidence |
|---|---|---|---|
| **[code-buddy](https://github.com/infinitycastle147/code-buddy)** | How do you understand a codebase you did not write? | Conversational AI over the code, automated insights and visual exploration. Next.js and Python. | [Live demo](https://code-buddy-phi.vercel.app) · [Source](https://github.com/infinitycastle147/code-buddy) |
| **[reel-zero](https://github.com/infinitycastle147/reel-zero)** | Can one text prompt become a finished 60-second vertical video? | Spec-driven build: product requirements, architecture and feature docs first. Remotion rendering, Supabase, Stripe. | [Live demo](https://reel-zero.vercel.app) · [Specs](https://github.com/infinitycastle147/reel-zero/tree/main/docs) |
| **[videosearch](https://github.com/infinitycastle147/videosearch)** | Can you find a moment in your videos by describing it in plain English? | Sample a frame every 5 seconds, embed with CLIP ViT-B/32 through ONNX Runtime, rank by cosine similarity. Runs locally. | [Source and tests](https://github.com/infinitycastle147/videosearch) |

## More investigations

| Case | The question | Method |
|---|---|---|
| [key-sense](https://github.com/infinitycastle147/key-sense) | Why am I slow at typing, and did the practice actually fix it? | Capture every keystroke, diagnose with a deterministic statistics engine (bigram latency, error types, finger attribution), then measure whether the prescribed drills worked. |
| [form-lab](https://github.com/infinitycastle147/form-lab) | Which OCR approach extracts scanned forms best? | Four independent extraction routes against one fixed template and one output schema, so they are directly comparable. |
| [chess-evaluator](https://github.com/infinitycastle147/chess-evaluator) | Why did I play that bad move, not just that the evaluation dropped? | Stockfish analysis of every position, then an explanation layer on top of the engine's numbers. |
| [voice-agent](https://github.com/infinitycastle147/voice-agent) | Can a support voice agent be interrupted naturally and still be trustworthy? | Realtime speech pipeline with guarded lookups, live notes, latency experiments and cost estimates. Pipecat and Gemini. |
| [margin-pdf-voice-agent](https://github.com/infinitycastle147/margin-pdf-voice-agent) | Can you talk to a PDF and get answers grounded in its pages? | PDF extraction into numbered pages, page-search tools for the voice agent, and a background graph of evidence-backed relationships. |
| [paper-generator](https://github.com/infinitycastle147/paper-generator) | Can practice tests be fresh every day from your own material? | A daily generated question paper and answer key as PDFs. |

## Instruments

| | |
|---|---|
| **Languages** | TypeScript, Python, Java, JavaScript, Shell, LaTeX |
| **Web** | Next.js, React, Vite, Tailwind CSS, shadcn/ui |
| **Backend** | Node.js, Spring Boot, Flask, FastAPI |
| **Data** | PostgreSQL, Supabase, MongoDB, Neo4j |
| **AI** | Gemini, CLIP and ONNX Runtime, LangGraph, Pipecat for realtime voice |
| **Delivery** | Docker, GitHub Actions, Vercel |

## Lab notes

- [fieldnotes-learning-workflow](https://github.com/infinitycastle147/fieldnotes-learning-workflow): the six-stage routine and prompt library I use to learn new things.
- [infinity-castle](https://github.com/infinitycastle147/infinity-castle): my private Markdown knowledge base, with wikilinks and a knowledge graph.
- [ghswitch-script](https://github.com/infinitycastle147/ghswitch-script): a small CLI for switching between GitHub accounts.

## Résumé

[Read it online](https://infinitycastle147.github.io/resume/). It is built from LaTeX and published automatically.

<sub>Older coursework and prototypes are archived or kept private on purpose. This page lists what I would stand behind.</sub>
