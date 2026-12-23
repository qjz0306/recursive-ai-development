---
title: Recursive AI Development Simulator
emoji: 📊
colorFrom: blue
colorTo: indigo
sdk: static
license: mit
app_file: index.html
fullWidth: true
short_description: Compare four ways to allocate limited time and compute.
tags:
  - scheduling
  - simulation
  - resource-allocation
  - recursive-self-improvement
  - reproducibility
---

# Recursive AI Development Simulator

**When should an AI tool build its successor?** Compare direct science, a fixed developer, at most one adoption and unrestricted recursion. Every strategy can stop when further upgrades would hurt.

[Read the model](../web/model.md) · [GitHub companion and replication](https://github.com/qjz0306/recursive-ai-development)

Start with the **192** scenario and select the two optimal rows. The third adoption saves two compute units but delays the last release by four slots. Then choose **48** to see why less work can still mean exactly the same science. Select a bar for that strategy’s allocations. When a plan has several paths, change the path number. Expand the schedule or export it as CSV.

All outputs are synthetic. Version 3 uses finite, deterministic, sequential jobs. The calculation counts the extra value of recursion against the best fixed developer. The design has no calibration to physical GPU-hours. It gives no universal investment fraction.

## Run the exact same engine locally

The Space uses a Web Worker, Pyodide and the same Python files as the companion package. First load downloads the packaged Python runtime. Inputs stay in the browser. No GPU, hosted inference, application server or paid API is required. A modern browser must allow WebAssembly and workers.

From the standalone Space checkout (export with the companion repository’s tools/space.py first if needed), use Node 22 or later and a static web server.

```sh
npm ci --ignore-scripts
npm run build
npm test
python -m http.server 7860 --bind 127.0.0.1 --directory dist
```

Open http://127.0.0.1:7860/ in a browser. Do not open the HTML as a file. To check all reference rows in WebAssembly run `node verify.mjs ../recursive-ai-development/results` with the companion repository alongside this one. [Runtime notices](THIRD_PARTY.md).

## Publish a static copy

Build locally with the commands above. Copy the contents of `dist/` into the root of the exported Space alongside its source files, preserving the `runtime/` and `notices/` folders. Keep `node_modules/` and the build folder itself out of the upload. The Space serves the root `index.html` directly without a hosted build. `SOURCE.sha256` covers the exported sources and license notices. Rebuild the generated assets from the locked npm dependencies.

**Research basis** · Jinze Qu, *When Should AI Tools Build Their Successors? The Value of Recursive Development Under Time and Compute Limits*, working paper v3, 2026. Submitted to Journal of Scheduling. No claim of acceptance. The study and implementation used substantial AI assistance.
