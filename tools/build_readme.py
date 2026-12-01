#!/usr/bin/env python3
"""Writes README.md from the generated panels. Run after tools/build_visuals.py.

Layout rules:
  * One horizontal layout for every screen size. Phone variants are disabled (PHONE_VARIANTS=1 turns them
    on) because GitHub's theme switcher ignored their width condition and served them on desktop.
  * Mini cards are 49% wide each, so they always sit two per row (GitHub's column is too narrow for two 440px images).
  * Dark/light variants follow the GitHub theme through prefers-color-scheme sources.
"""
import os

G = 'https://github.com/infinitycastle147/'
PHONE_VARIANTS = os.environ.get('PHONE_VARIANTS') == '1'  # off: see tools/build_visuals.py
ROOT = os.path.join(os.path.dirname(__file__), '..')


def pic(name, alt, mobile=False, width='100%'):
    src = ''
    if mobile and PHONE_VARIANTS:
        src += (f'  <source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="assets/{name}-m-dark.svg">\n'
                f'  <source media="(prefers-color-scheme: light) and (max-width: 600px)" srcset="assets/{name}-m-light.svg">\n')
    src += (f'  <source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">\n'
            f'  <source media="(prefers-color-scheme: light)" srcset="assets/{name}-light.svg">\n')
    return f'<picture>\n{src}  <img alt="{alt}" src="assets/{name}-dark.svg" width="{width}">\n</picture>'


def link(url, inner):
    return f'<a href="{url}">\n{inner}\n</a>'


CASES = [
    ('code-buddy',
     'Case 001, code-buddy: how do you understand a codebase you did not write? Diagram: code, then a dependency map, then an answer. Live demo.',
     ('Live demo', 'https://code-buddy-phi.vercel.app'), ('Docs', G + 'code-buddy/tree/HEAD/documentation')),
    ('reel-zero',
     'Case 002, reel-zero: can one text prompt become a finished 60-second vertical video? Diagram: prompt, script, visuals, voice and render pipeline, then a reel. Live demo.',
     ('Live demo', 'https://reel-zero.vercel.app'), ('Specs and architecture', G + 'reel-zero/tree/HEAD/docs')),
    ('videosearch',
     'Case 003, videosearch: can you find a moment in your videos by describing it in plain English? Diagram: frames sampled every 5 seconds, a text query turned into a vector, ranked moments.',
     ('Source and tests', G + 'videosearch'), ('Docs', G + 'videosearch/tree/HEAD/docs')),
]

MINIS = [
    ('key-sense', 'Case 004, key-sense: why am I slow at typing, and did the practice actually fix it? Keyboard heat map with diagnose, prescribe, re-measure.'),
    ('form-lab', 'Case 005, form-lab: which OCR approach extracts scanned forms best? Four extraction routes into one schema.'),
    ('chess-evaluator', 'Case 006, chess-evaluator: why did I play that move, not just that the evaluation dropped? Evaluation line with the blunder marked.'),
    ('voice-agent', 'Case 007, voice-agent: can a support voice agent be interrupted naturally and still be trustworthy? Waveform with a user interruption.'),
    ('margin-pdf-voice-agent', 'Case 008, margin-pdf-voice-agent: can you talk to a PDF and get answers grounded in its pages? Pages, search, evidence graph.'),
    ('paper-generator', 'Case 009, paper-generator: can practice tests be fresh every day from your own material? Question sheet and answer key, generated daily.'),
]

PLAIN = '''<details>
<summary>Plain-text version</summary>

I build software the way an investigator works a case: find out what is actually wrong, state what I expect to see, run the smallest test that could prove me wrong, and keep the evidence next to the code.

**Featured case files**

- [code-buddy](https://github.com/infinitycastle147/code-buddy): How do you understand a codebase you did not write? Conversational AI over the code, automated insights and visual exploration. Next.js and Python. [Live demo](https://code-buddy-phi.vercel.app).
- [reel-zero](https://github.com/infinitycastle147/reel-zero): Can one text prompt become a finished 60-second vertical video? Spec-driven build with Remotion rendering, Supabase and Stripe. [Live demo](https://reel-zero.vercel.app).
- [videosearch](https://github.com/infinitycastle147/videosearch): Can you find a moment in your videos by describing it in plain English? Frames sampled every 5 seconds, embedded with CLIP ViT-B/32 through ONNX Runtime, ranked by cosine similarity. Runs locally.

**More investigations**

- [key-sense](https://github.com/infinitycastle147/key-sense): Why am I slow at typing, and did the practice actually fix it?
- [form-lab](https://github.com/infinitycastle147/form-lab): Which OCR approach extracts scanned forms best?
- [chess-evaluator](https://github.com/infinitycastle147/chess-evaluator): Why did I play that move, not just that the evaluation dropped?
- [voice-agent](https://github.com/infinitycastle147/voice-agent): Can a support voice agent be interrupted naturally and still be trustworthy?
- [margin-pdf-voice-agent](https://github.com/infinitycastle147/margin-pdf-voice-agent): Can you talk to a PDF and get answers grounded in its pages?
- [paper-generator](https://github.com/infinitycastle147/paper-generator): Can practice tests be fresh every day from your own material?

**Instruments:** TypeScript, Python, Java, JavaScript, Shell, LaTeX · Next.js, React, Vite, Tailwind CSS, shadcn/ui · Node.js, Spring Boot, Flask, FastAPI · PostgreSQL, Supabase, MongoDB, Neo4j · Gemini, CLIP and ONNX Runtime, LangGraph, Pipecat · Docker, GitHub Actions, Vercel.

</details>
'''


def main():
    out = '<div align="center">\n\n' + pic('hero', 'Case file No. 147, infinitycastle147. Investigating problems. Building evidence-backed software.', True) + '\n\n</div>\n\n'
    out += pic('method', 'Method: observe, hypothesise, test, measure, ship, then iterate until the data agrees.', True) + '\n\n'
    for name, alt, (t1, u1), (t2, u2) in CASES:
        out += ('<div align="center">\n\n' + link(G + name, pic('case-' + name, alt, True))
                + f'\n\n[{t1}]({u1}) · [{t2}]({u2})\n\n</div>\n\n')
    out += '<div align="center">\n\n' + '\n'.join(link(G + n, pic('mini-' + n, alt, False, '49%')) for n, alt in MINIS) + '\n\n</div>\n\n'
    out += pic('instruments', 'Instruments. Languages: TypeScript, Python, Java, JavaScript, Shell, LaTeX. Web: Next.js, React, Vite, Tailwind CSS, shadcn/ui. Backend: Node.js, Spring Boot, Flask, FastAPI. Data: PostgreSQL, Supabase, MongoDB, Neo4j. AI: Gemini, CLIP with ONNX Runtime, LangGraph, Pipecat. Delivery: Docker, GitHub Actions, Vercel.', True) + '\n\n'
    out += ('<div align="center">\n\n[Résumé](https://infinitycastle147.github.io/resume/) · '
            f'[fieldnotes-learning-workflow]({G}fieldnotes-learning-workflow) · [infinity-castle]({G}infinity-castle) · '
            f'[ghswitch-script]({G}ghswitch-script)\n\n</div>\n\n')
    out += pic('footer', 'End of file. Next investigation.', True) + '\n\n' + PLAIN
    open(os.path.join(ROOT, 'README.md'), 'w', encoding='utf-8').write(out)
    print('README.md written')


if __name__ == '__main__':
    main()
