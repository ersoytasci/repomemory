from __future__ import annotations

"""Detect primary technology stack for routing analyzers."""


def primary_stack(frameworks: list[str]) -> str:
    joined = " ".join(frameworks).lower()
    if "laravel" in joined:
        return "laravel"
    if "django" in joined:
        return "django"
    if "symfony" in joined:
        return "symfony"
    if "next.js" in joined or "nextjs" in joined:
        return "nextjs"
    if "nuxt" in joined:
        return "nuxt"
    if "react" in joined:
        return "react"
    if "vue" in joined:
        return "vue"
    if "svelte" in joined:
        return "svelte"
    if "express" in joined:
        return "express"
    if "go module" in joined:
        return "go"
    if "rust" in joined or "cargo" in joined:
        return "rust"
    if "ruby" in joined:
        return "ruby"
    if "python" in joined:
        return "python"
    if "php" in joined or "composer" in joined:
        return "php"
    if "node" in joined or "vite" in joined:
        return "node"
    return "generic"
