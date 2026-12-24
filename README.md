# My Learnings — Textbooks, Exercises, and Tools

25+ years of software engineering, written down.

This repository is my personal learning system: full textbooks I wrote section by section, exercises, and the scripts that keep it all organized. Built while working at BGP, CGG, Bloomberg, and Apple.

## What's inside

- **Textbooks** (`0_textbooks/`) — modern C++ (C++11/17/20), low-latency systems, databases, operating systems, distributed systems, software engineering and design patterns, Python, algorithms, and web development. Thousands of Markdown sections with diagrams, examples, and cross-links.
- **Exercises** (`1_exercises/`) — C++, Bash, Python, and a layered web-server exercise (RESTful API, SQLite, load balancer, MVVM client).
- **Scripts** (`a_scripts/`) — the tooling that builds and maintains the textbooks: generate a book from a JSON outline, split a chapter into sections, check and repair links, renumber headings, normalize tables and code fences, and a dashboard that shows what changed recently.
- **Outlines** (`b_jsons/`) — JSON outlines that drive book generation.
- **Dashboard** (`c_dashboards/`) — a local page listing every book and exercise by most recent change.

## Highlights

- **Modern C++** — concurrency, multithreading, real-time and low-latency design, design patterns in C++.
- **A book that maintains itself** — every section has a stable UUID link, so renames never break cross-references. One command rebuilds navigation, tables of contents, and numbering.
- **Explicit code** — exercises name every concept in the code: HTTP methods, layers, routers, controllers, view models. Nothing hidden in defaults.

## About the author

Hua Fan — principal architect and founder of **Infinite Future Inc.**, a software engineering company for modern C++, real-time and financial systems, web/mobile/cloud products, databases, consulting, and training.

👉 https://infinitefuture.app
