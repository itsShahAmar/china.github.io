# Contributing to Chinese Viral Videos Factory

Thank you for your interest in contributing to the **Chinese Viral Videos Factory**! This project is a fully automated YouTube Shorts pipeline that explains viral Chinese-platform videos to US English-speaking audiences. We welcome contributions of all kinds.

## Table of Contents

- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [What We Welcome](#what-we-welcome)
- [Content Guidelines](#content-guidelines)
- [Code Style](#code-style)
- [Testing](#testing)
- [Pull Request Checklist](#pull-request-checklist)

---

## Getting Started

1. **Fork** the repository on GitHub.
2. **Clone** your fork locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/china.github.io.git
   cd china.github.io
   ```
3. **Create a branch** for your feature or fix:
   ```bash
   git checkout -b feature/your-feature-name
   ```

---

## Development Setup

### Prerequisites

- Python 3.11+
- `pip` or `pip3`

### Install dependencies

```bash
pip install -r requirements.txt
```

### Environment variables

Copy and configure your local environment secrets (never commit these):

```bash
# API keys used by the pipeline
export YOUTUBE_CLIENT_ID=...
export YOUTUBE_CLIENT_SECRET=...
export PEXELS_API_KEY=...
export NEWSAPI_KEY=...
export OPENROUTER_API_KEY=...
export PIXABAY_API_KEY=...
export UNSPLASH_ACCESS_KEY=...
```

### Run the test suite

```bash
python -m pytest tests/ -v
```

---

## What We Welcome

We are especially excited about contributions in these areas:

### 🔍 New Chinese Platform Topic Discovery
- Improve the `src/trending.py` logic to surface more relevant viral topics from Douyin, Bilibili, Weibo, Xiaohongshu, and Kuaishou.
- Add new keyword sets or scoring heuristics for different content categories.

### 🎭 New Content Category Hooks
- Add new template hooks and script structures in `src/scriptwriter.py` for under-represented content categories (e.g., Chinese technology, Chinese wildlife, Chinese elderly viral moments).

### 🎨 New Style Packs
- Add new style packs to `src/style_packs.py` that suit specific Chinese viral content categories.
- Ensure each new style pack has a descriptive `target_content` list.

### 🐛 Bug Fixes
- Fix any pipeline issues — video encoding, API handling, subtitle rendering, audio mixing.
- Improve error handling and fallback logic in any source module.

### 📖 Documentation
- Improve the README, add inline docstrings, correct typos, clarify setup steps.
- Add examples of generated videos or explain pipeline stages more clearly.

---

## Content Guidelines

All content generated or guided by this project must adhere to the following principles:

### ✅ Culturally Respectful
- Approach Chinese culture, people, and platforms with genuine curiosity and respect.
- Do not use stereotypes, mockery, or dehumanizing framing.
- Provide cultural context to help US audiences understand without condescension.

### ✅ Informative for US Audiences
- Content should explain **what is happening** and **why it is interesting** to someone unfamiliar with Chinese internet culture.
- Assume the viewer is curious but has no prior knowledge of Chinese social media platforms.

### ✅ No Misinformation
- Do not generate, suggest, or include scripts that contain unverified claims, misleading statistics, or politically biased framing.
- Scripts should describe observable viral moments, not make political judgments.

### ✅ Wholesome / Educational / Entertaining
- Content must be appropriate for all ages.
- Humor must be situational and gentle — never at the expense of individuals or cultural groups.
- Content should leave viewers feeling informed, entertained, or genuinely impressed.

---

## Code Style

- Follow **PEP 8** for all Python code.
- Use type hints for all public function signatures.
- Write clear, concise **docstrings** for all modules, classes, and public functions.
- Keep lines to a maximum of **100 characters**.
- Use `from __future__ import annotations` at the top of all Python source files.
- Prefer explicit over implicit — don't use magic numbers or undocumented constants.

---

## Testing

- All new features must include corresponding tests in the `tests/` directory.
- Tests must **not** make real network calls — mock all external dependencies using `unittest.mock`.
- Run the full suite before opening a PR:
  ```bash
  python -m pytest tests/ -v --tb=short
  ```
- Aim for high branch coverage on new code (at least 80%).

---

## Pull Request Checklist

Before opening a pull request, please confirm:

- [ ] My changes are on a feature branch (not `main` directly).
- [ ] I have run `python -m pytest tests/ -v` and all tests pass.
- [ ] I have added tests for any new functionality.
- [ ] My code follows PEP 8 and includes docstrings.
- [ ] I have not committed API keys, secrets, or personal tokens.
- [ ] I have updated `README.md` or relevant docs if my change affects user-facing behavior.
- [ ] My content additions follow the [Content Guidelines](#content-guidelines) above.
- [ ] I have filled in the pull request template completely.

---

## Need Help?

Open a [GitHub Issue](../../issues) with the `question` label. We are happy to guide you through setup or discuss ideas before you start coding.

Thank you for helping make the Chinese Viral Videos Factory better! 🇨🇳🎬
