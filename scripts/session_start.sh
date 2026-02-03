#!/bin/bash
# Model Router - Session Start Hook
# Displays routing status and recommendations at the start of each Claude Code session

set -euo pipefail

CONFIG_DIR="$HOME/.model-router"
CONFIG_FILE="$CONFIG_DIR/config.yaml"

# Check if Model Router is configured
if [ ! -f "$CONFIG_FILE" ]; then
    # Silent exit - don't show on first ever session
    exit 0
fi

# Simple YAML parser for shell
get_yaml_value() {
    local key=$1
    local file=$2
    grep "^${key}:" "$file" 2>/dev/null | sed 's/^[^:]*: *//' | sed 's/^["\x27]//' | sed 's/["\x27]$//'
}

# Read configuration
PROFILE=$(get_yaml_value "profile" "$CONFIG_FILE" || echo "balanced")
ROUTING=$(get_yaml_value "routing" "$CONFIG_FILE" || echo "preserve_claude")

# Get subscription status
CLAUDE_PRO=$(get_yaml_value "claude_pro" "$CONFIG_FILE" || echo "true")
CHATGPT_PLUS=$(get_yaml_value "chatgpt_plus" "$CONFIG_FILE" || echo "false")
GOOGLE_AI_PRO=$(get_yaml_value "google_ai_pro" "$CONFIG_FILE" || echo "false")

# Check Ollama status
OLLAMA_ENABLED=$(get_yaml_value "enabled" "$CONFIG_FILE" || echo "false")
OLLAMA_STATUS="✗"
OLLAMA_MODELS=""

if [ "$OLLAMA_ENABLED" = "true" ]; then
    if curl -s -f http://localhost:11434/api/tags >/dev/null 2>&1; then
        OLLAMA_STATUS="✓"
        # Get model count
        MODEL_COUNT=$(curl -s http://localhost:11434/api/tags 2>/dev/null | grep -o '"name"' | wc -l | tr -d ' ')
        if [ "$MODEL_COUNT" -gt 0 ]; then
            OLLAMA_MODELS=" ($MODEL_COUNT models)"
        fi
    fi
fi

# Format subscription checkmarks
[ "$CLAUDE_PRO" = "true" ] && CLAUDE_CHECK="✓" || CLAUDE_CHECK="✗"
[ "$CHATGPT_PLUS" = "true" ] && GPT_CHECK="✓" || GPT_CHECK="✗"
[ "$GOOGLE_AI_PRO" = "true" ] && GEMINI_CHECK="✓" || GEMINI_CHECK="✗"

# Translate routing preference to display name
case "$ROUTING" in
    preserve_claude) ROUTING_DISPLAY="ChatGPT + Gemini first (preserve Claude)" ;;
    quality_first) ROUTING_DISPLAY="Claude first (best quality)" ;;
    budget_first) ROUTING_DISPLAY="Cheapest first (maximize free/local)" ;;
    ask_each_time) ROUTING_DISPLAY="Ask each time" ;;
    *) ROUTING_DISPLAY="$ROUTING" ;;
esac

# Display status
echo ""
echo "┌─ Model Router ────────────────────────────────────────┐"
echo "│ Profile: $PROFILE │ Routing: $ROUTING_DISPLAY"
echo "├───────────────────────────────────────────────────────┤"
echo "│ Subscriptions: Claude $CLAUDE_CHECK  ChatGPT $GPT_CHECK  Gemini $GEMINI_CHECK                │"
echo "│ Local models: Ollama $OLLAMA_STATUS$OLLAMA_MODELS                           │"
echo "├───────────────────────────────────────────────────────┤"

# Show recommendations based on routing preference
case "$ROUTING" in
    preserve_claude)
        echo "│ Recommended routing:                                  │"
        echo "│   • Code tasks → GPT-5.2 (preserve Claude)          │"
        if [ "$OLLAMA_STATUS" = "✓" ]; then
            echo "│   • Reasoning → DeepSeek R1 (free, local)            │"
        else
            echo "│   • Reasoning → Gemini 3 Pro                         │"
        fi
        echo "│   • Critical → Claude Opus (best quality)            │"
        ;;
    quality_first)
        echo "│ Recommended routing:                                  │"
        echo "│   • Critical → Claude Opus                           │"
        echo "│   • Code → Claude Sonnet                             │"
        echo "│   • General → Claude Sonnet                          │"
        ;;
    budget_first)
        if [ "$OLLAMA_STATUS" = "✓" ]; then
            echo "│ Recommended routing:                                  │"
            echo "│   • Most tasks → Ollama models (free)                │"
            echo "│   • Complex → Gemini Flash (cheap)                   │"
            echo "│   • Critical only → Claude                           │"
        else
            echo "│ Recommended routing:                                  │"
            echo "│   • Most tasks → Gemini Flash (cheap)                │"
            echo "│   • Critical only → Claude                           │"
        fi
        ;;
    *)
        echo "│ Run /model-router:recommend for task-specific advice │"
        ;;
esac

echo "└───────────────────────────────────────────────────────┘"
echo ""

# Show warnings if any
WARNINGS=()

# Check for CLI tools if subscriptions are enabled
if [ "$CHATGPT_PLUS" = "true" ]; then
    if ! command -v codex &>/dev/null; then
        WARNINGS+=("Codex CLI not found. Install: npm install -g @openai/codex")
    fi
fi

if [ "$GOOGLE_AI_PRO" = "true" ]; then
    if ! command -v gemini &>/dev/null; then
        WARNINGS+=("Gemini CLI not found. Install: npm install -g @google/gemini-cli")
    fi
fi

# Show warnings if any
if [ ${#WARNINGS[@]} -gt 0 ]; then
    echo "⚠ Setup needed:"
    for warning in "${WARNINGS[@]}"; do
        echo "  • $warning"
    done
    echo ""
fi

# Quick commands reminder (only show occasionally - every 10th session)
SESSIONS_FILE="$CONFIG_DIR/.sessions"
if [ -f "$SESSIONS_FILE" ]; then
    SESSIONS=$(cat "$SESSIONS_FILE")
else
    SESSIONS=0
fi
SESSIONS=$((SESSIONS + 1))
echo "$SESSIONS" > "$SESSIONS_FILE"

if [ $((SESSIONS % 10)) -eq 0 ]; then
    echo "💡 Tip: /model-router:help for all commands"
    echo ""
fi
