from __future__ import annotations

from repomemory.core.intelligence import CodebaseStructure, DomainMap


def build_mermaid_graph(domain_map: DomainMap, codebase: CodebaseStructure | None = None) -> str:
    if not domain_map.available:
        return "flowchart TB\n  unknown[No structure map available]"

    stack = domain_map.stack or "generic"

    if stack == "laravel":
        return _laravel_graph(domain_map)

    return _generic_graph(domain_map, codebase)


def _laravel_graph(domain_map: DomainMap) -> str:
    lines = ["flowchart TB", "  subgraph HTTP", "    controllers[Controllers]"]
    if domain_map.route_modules:
        routes = " | ".join(domain_map.route_modules[:8])
        lines.append(f"    routes[\"{routes}\"]")
        lines.append("    controllers --> routes")
    lines.append("  end")

    if domain_map.services:
        lines.append("  subgraph Services")
        for svc in domain_map.services[:8]:
            lines.append(f"    {_node_id(svc)}[{svc}]")
        lines.append("    controllers --> Services")
        lines.append("  end")

    if domain_map.models:
        lines.append("  subgraph Models")
        for model in domain_map.models[:10]:
            lines.append(f"    {_node_id(model)}[{model}]")
        if domain_map.services:
            lines.append("    Services --> Models")
        else:
            lines.append("    controllers --> Models")
        lines.append("  end")
    return "\n".join(lines)


def _generic_graph(domain_map: DomainMap, codebase: CodebaseStructure | None) -> str:
    lines = ["flowchart TB", f"  root[\"{stack_label(domain_map.stack)}\"]"]
    for domain in domain_map.domains[:12]:
        node = _node_id(domain.name)
        label = domain.name.replace("/", "_")[:30]
        lines.append(f"  {node}[\"{label}\"]")
        lines.append(f"  root --> {node}")
    if codebase and codebase.entry_points:
        ep = codebase.entry_points[0].replace("/", "_")[:30]
        lines.append(f"  entry[\"entry: {ep}\"]")
        lines.append("  root --> entry")
    return "\n".join(lines)


def stack_label(stack: str) -> str:
    labels = {
        "react": "React app",
        "nextjs": "Next.js app",
        "vue": "Vue app",
        "django": "Django app",
        "go": "Go project",
        "rust": "Rust project",
        "python": "Python project",
        "node": "Node project",
    }
    return labels.get(stack, "Codebase")


def _node_id(name: str) -> str:
    safe = "".join(c if c.isalnum() else "_" for c in name)
    return safe[:40] or "node"
