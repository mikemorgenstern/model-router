#!/usr/bin/env python3
"""
Model Router - Environment Detection

Detects available AI tools and models on the user's system:
- Ollama (local or remote)
- Gemini CLI
- Codex CLI
- System specs for local model recommendations
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def run_command(cmd: list[str], timeout: int = 10) -> tuple[bool, str]:
    """Run a command and return (success, output)."""
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return result.returncode == 0, result.stdout.strip()
    except subprocess.TimeoutExpired:
        return False, "timeout"
    except FileNotFoundError:
        return False, "not found"
    except Exception as e:
        return False, str(e)


def detect_ollama() -> dict[str, Any]:
    """Detect Ollama installation and available models."""
    result = {
        "installed": False,
        "running": False,
        "host": "localhost",
        "port": 11434,
        "models": [],
        "large_models": [],
        "notes": []
    }

    # Check if ollama CLI is installed
    ollama_path = shutil.which("ollama")
    if ollama_path:
        result["installed"] = True
        result["notes"].append(f"Ollama CLI found at {ollama_path}")

    # Check if Ollama server is running (try localhost first)
    try:
        import urllib.request
        url = f"http://localhost:11434/api/tags"
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=5) as response:
            if response.status == 200:
                result["running"] = True
                data = json.loads(response.read().decode())
                models = [m["name"] for m in data.get("models", [])]
                result["models"] = models

                # Identify large models (useful for routing)
                large_models = [m for m in models if any(
                    size in m.lower() for size in ["70b", "32b", "65b", "34b"]
                )]
                result["large_models"] = large_models

                if large_models:
                    result["notes"].append(f"Large models available: {', '.join(large_models)}")
                elif models:
                    result["notes"].append("Only small models detected. Consider pulling larger models for better quality.")
    except Exception:
        if result["installed"]:
            result["notes"].append("Ollama installed but server not running. Start with: ollama serve")

    return result


def detect_gemini_cli() -> dict[str, Any]:
    """Detect Gemini CLI installation and authentication."""
    result = {
        "installed": False,
        "authenticated": False,
        "path": None,
        "notes": []
    }

    # Check if gemini CLI is installed
    gemini_path = shutil.which("gemini")
    if gemini_path:
        result["installed"] = True
        result["path"] = gemini_path
        result["notes"].append(f"Gemini CLI found at {gemini_path}")

        # Test authentication by running a simple command
        success, output = run_command(["gemini", "-y", "-p", "say 'test'"], timeout=15)
        if success and "error" not in output.lower():
            result["authenticated"] = True
            result["notes"].append("Gemini CLI authenticated and working")
        else:
            result["notes"].append("Gemini CLI found but not authenticated. Run: gemini auth")
    else:
        result["notes"].append("Gemini CLI not found. Install with: npm install -g @google/gemini-cli")

    return result


def detect_codex_cli() -> dict[str, Any]:
    """Detect Codex CLI installation and authentication."""
    result = {
        "installed": False,
        "authenticated": False,
        "path": None,
        "notes": []
    }

    # Check if codex CLI is installed
    codex_path = shutil.which("codex")
    if codex_path:
        result["installed"] = True
        result["path"] = codex_path
        result["notes"].append(f"Codex CLI found at {codex_path}")

        # Test authentication
        success, output = run_command(["codex", "exec", "-m", "gpt-5.2", "say 'test'"], timeout=15)
        if success and "error" not in output.lower():
            result["authenticated"] = True
            result["notes"].append("Codex CLI authenticated and working")
        else:
            result["notes"].append("Codex CLI found but not authenticated. Run: codex auth")
    else:
        result["notes"].append("Codex CLI not found. Install with: npm install -g @openai/codex")

    return result


def detect_system_specs() -> dict[str, Any]:
    """Detect system specifications for local model recommendations."""
    result = {
        "os": sys.platform,
        "ram_gb": None,
        "gpu": None,
        "can_run_70b": False,
        "can_run_32b": False,
        "notes": []
    }

    # Detect RAM
    if sys.platform == "darwin":
        success, output = run_command(["sysctl", "-n", "hw.memsize"])
        if success:
            try:
                ram_bytes = int(output)
                ram_gb = ram_bytes / (1024 ** 3)
                result["ram_gb"] = round(ram_gb, 1)
            except ValueError:
                pass
    elif sys.platform == "linux":
        try:
            with open("/proc/meminfo") as f:
                for line in f:
                    if line.startswith("MemTotal:"):
                        kb = int(line.split()[1])
                        result["ram_gb"] = round(kb / (1024 ** 2), 1)
                        break
        except Exception:
            pass

    # Check if system can run large models
    if result["ram_gb"]:
        if result["ram_gb"] >= 48:
            result["can_run_70b"] = True
            result["can_run_32b"] = True
            result["notes"].append(f"{result['ram_gb']}GB RAM - can run 70B models")
        elif result["ram_gb"] >= 24:
            result["can_run_32b"] = True
            result["notes"].append(f"{result['ram_gb']}GB RAM - can run 32B models (not 70B)")
        elif result["ram_gb"] >= 16:
            result["notes"].append(f"{result['ram_gb']}GB RAM - can run small models (7B-13B)")
        else:
            result["notes"].append(f"{result['ram_gb']}GB RAM - insufficient for local models")

    # Detect GPU (NVIDIA)
    success, output = run_command(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"])
    if success:
        result["gpu"] = output
        result["notes"].append(f"NVIDIA GPU detected: {output}")

    return result


def detect_anthropic_keys() -> dict[str, Any]:
    """Detect Anthropic API keys in environment."""
    result = {
        "api_key_set": False,
        "admin_api_key_set": False,
        "org_id_set": False,
        "notes": []
    }

    if os.environ.get("ANTHROPIC_API_KEY"):
        result["api_key_set"] = True
        result["notes"].append("ANTHROPIC_API_KEY is set")

    if os.environ.get("ANTHROPIC_ADMIN_API_KEY"):
        result["admin_api_key_set"] = True
        result["notes"].append("ANTHROPIC_ADMIN_API_KEY is set (usage tracking available)")

    if os.environ.get("ANTHROPIC_ORG_ID"):
        result["org_id_set"] = True

    return result


def detect_all() -> dict[str, Any]:
    """Run all detection and return combined results."""
    return {
        "ollama": detect_ollama(),
        "gemini_cli": detect_gemini_cli(),
        "codex_cli": detect_codex_cli(),
        "system": detect_system_specs(),
        "anthropic": detect_anthropic_keys()
    }


def main():
    """Run detection and print results."""
    import argparse

    parser = argparse.ArgumentParser(description="Detect Model Router environment")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--component", choices=["ollama", "gemini", "codex", "system", "anthropic"],
                       help="Only detect specific component")
    args = parser.parse_args()

    if args.component:
        detectors = {
            "ollama": detect_ollama,
            "gemini": detect_gemini_cli,
            "codex": detect_codex_cli,
            "system": detect_system_specs,
            "anthropic": detect_anthropic_keys
        }
        results = detectors[args.component]()
    else:
        results = detect_all()

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        # Pretty print
        def print_section(name: str, data: dict):
            print(f"\n{'=' * 40}")
            print(f"  {name.upper()}")
            print('=' * 40)
            for key, value in data.items():
                if key == "notes":
                    if value:
                        print(f"\n  Notes:")
                        for note in value:
                            print(f"    - {note}")
                elif isinstance(value, list):
                    if value:
                        print(f"  {key}: {', '.join(value)}")
                else:
                    status = ""
                    if isinstance(value, bool):
                        status = " [OK]" if value else ""
                    print(f"  {key}: {value}{status}")

        if args.component:
            print_section(args.component, results)
        else:
            for name, data in results.items():
                print_section(name, data)


if __name__ == "__main__":
    main()
