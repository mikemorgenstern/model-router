# Contributing to Model Router

Thanks for your interest in improving Model Router! This guide will help you contribute model recommendations, bug fixes, or new features.

## Types of Contributions

### 1. Model Recommendation Updates

The most valuable contributions are updates to model recommendations based on:
- New model releases
- Updated benchmarks
- Real-world performance data
- Cost changes

#### How to Submit

1. Fork the repository
2. Update `data/models.yaml` with your changes
3. Include benchmark citations in your PR description
4. Submit a pull request

#### Model Update Template

```yaml
# In data/models.yaml

models:
  new-model-name:
    provider: [anthropic/openai/google/ollama]
    model_id: [official model ID]
    subscription: [subscription_type or null for free]
    cli: [cli tool name or null]
    cost_tier: [free/cheap/moderate/expensive]
    benchmarks:
      humaneval: [score]
      swe_bench: [score]
      # Add relevant benchmarks
    notes: "Brief description and when to use"
```

**Required in PR description:**
- Links to official benchmark results
- Date of benchmark (models improve over time)
- Any caveats or limitations
- Suggested task types for this model

### 2. Task Type Recommendations

If you've found a model performs better for a specific task type:

```yaml
# In data/models.yaml

task_types:
  task_name:
    best: [model-name]
    runner_up: [model-name]
    budget: [model-name]
    notes: "Why this model is best for this task"
```

**Include in PR:**
- Your usage data (anonymized)
- Comparison with current recommendation
- Task examples where this model excels

### 3. Bug Reports

Found a bug? Please include:
- Model Router version: `/model-router:status`
- Steps to reproduce
- Expected vs actual behavior
- Error messages if any
- Your environment:
  - Claude Code version
  - OS (macOS/Linux/Windows)
  - Which CLIs installed (Codex/Gemini)

### 4. Feature Requests

Have an idea? Open a discussion first:
1. Check existing discussions/issues
2. Describe the use case
3. Explain why current features don't solve it
4. Suggest an implementation approach (optional)

## Development Setup

### Prerequisites

- Python 3.9+
- Claude Code installed
- Git

### Local Testing

1. Clone your fork:
```bash
git clone https://github.com/yourusername/model-router
cd model-router
```

2. Test locally:
```bash
# Install as local plugin
claude --plugin-dir ./model-router

# In Claude Code:
/model-router:setup
```

3. Make your changes

4. Test thoroughly:
```bash
/model-router:test [your-changes]
/model-router:status
/model-router:recommend code_review
```

## Code Standards

### YAML Files

- Use 2-space indentation
- Include comments for non-obvious values
- Maintain alphabetical order within sections
- Validate YAML syntax before committing

### Skill Files (SKILL.md)

- Clear trigger conditions
- Step-by-step instructions
- Example outputs
- Error handling guidance

### Scripts

- Include shebang: `#!/usr/bin/env python3` or `#!/bin/bash`
- Add docstrings/comments
- Handle errors gracefully
- Exit with appropriate codes

## Pull Request Process

1. **Create a branch**: `feature/add-gpt-5.3` or `fix/ollama-detection`

2. **Make your changes**:
   - Keep commits focused and atomic
   - Write clear commit messages
   - Update relevant documentation

3. **Test locally**:
   - Run `/model-router:setup` with your changes
   - Test all affected commands
   - Check for regressions

4. **Submit PR**:
   - Use PR template (appears automatically)
   - Link related issues
   - Include before/after comparisons
   - Add screenshots if UI changes

5. **Respond to feedback**:
   - Address review comments
   - Update based on suggestions
   - Re-test after changes

## PR Review Criteria

Your PR will be evaluated on:

✅ **Quality**
- Does it improve model recommendations?
- Is it backed by data/benchmarks?
- Does it maintain consistency?

✅ **Testing**
- Have you tested locally?
- Does it work across environments?
- Are edge cases handled?

✅ **Documentation**
- Are changes documented?
- Are examples provided?
- Is the rationale clear?

✅ **Compatibility**
- Does it work with existing configs?
- Does it break existing workflows?
- Is it backward compatible?

## Benchmark Citation Guidelines

When citing benchmarks:

**Required:**
- Benchmark name (HumanEval, SWE-bench, etc.)
- Score/percentage
- Date of evaluation
- Source URL

**Format:**
```yaml
benchmarks:
  humaneval: 92.0  # HumanEval (Dec 2025)
  swe_bench: 76.2  # SWE-bench Verified (Jan 2026)

# In research_sources section:
research_sources:
  - name: "Model X Evaluation Report"
    url: "https://example.com/benchmarks"
    date: "2026-01-15"
```

**Trusted sources:**
- Official model documentation
- Academic papers (arXiv, ACL, NeurIPS)
- Independent benchmarks (HuggingFace, LMArena)
- Company blog posts (for official announcements)

**Avoid:**
- Unverified Reddit/Twitter claims
- Benchmarks without methodology
- Self-reported scores without reproduction

## Community Guidelines

- Be respectful and constructive
- Focus on data and evidence
- Help others learn and improve
- Credit original work and ideas

## Questions?

- **Discussions**: For questions and ideas
- **Issues**: For bugs and feature requests
- **PR comments**: For implementation details

## Recognition

Contributors are recognized in:
- README contributors section
- Release notes
- Git commit history

Significant contributions may be highlighted in announcements.

---

Thank you for helping make Model Router better! 🚀
