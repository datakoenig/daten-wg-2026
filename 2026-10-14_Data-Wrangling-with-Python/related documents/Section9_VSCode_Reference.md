# VS Code Development Workflows for Fabric
## Reference Guide

---

## Quick Setup Checklist

### 1. Install VS Code Desktop
Download from [code.visualstudio.com](https://code.visualstudio.com/)

### 2. Essential Extensions (in order)

| Extension | Publisher | Purpose |
|-----------|-----------|---------|
| **Microsoft Fabric** | Microsoft | Connect to workspaces, sync notebooks, remote execution |
| **Python** | Microsoft | Python language support, debugging |
| **Pylance** | Microsoft | Fast IntelliSense, type checking |
| **Jupyter** | Microsoft | Notebook experience, cell execution |

### 3. Sign In
- Open Command Palette (`Cmd+Shift+P` / `Ctrl+Shift+P`)
- Type "Azure: Sign In"
- Use your organizational account (same as Fabric login)

### 4. Connect to Workspace
- Click the Fabric icon in the Activity Bar (left sidebar)
- Browse your workspaces
- Download notebooks to edit locally

---

## Recommended Extensions

### Git & Collaboration
| Extension | Purpose |
|-----------|---------|
| **GitLens** | Enhanced Git blame, history, comparisons |
| **Git Graph** | Visual branch history |

### Code Quality
| Extension | Purpose |
|-----------|---------|
| **Ruff** | Lightning-fast Python linting & formatting |
| **indent-rainbow** | Colorizes indentation levels |
| **Error Lens** | Shows errors inline |
| **YAML** | For pipeline definitions |

### AI Coding Assistants (pick one!)

**GitHub Copilot**
- Native VS Code integration
- Inline ghost-text suggestions
- Copilot Chat for conversations
- Also available in Fabric notebooks (preview)

**Claude**
- Claude extension for VS Code
- Claude Code (CLI) for terminal-based agentic coding
- Reasoning-focused assistance

---

## Git Workflows for Notebooks

### The Challenge
Notebooks are JSON files containing:
- Your code
- Cell outputs (DataFrames, charts, print statements)
- Execution counts
- Metadata

**Problem:** Every run creates "changes" even if code didn't change.

### Solutions

#### Option 1: nbstripout (Recommended)
```bash
# Install
pip install nbstripout

# Set up for repo (one-time)
nbstripout --install

# Now outputs are automatically stripped on commit
```

#### Option 2: Manual
Before committing:
- VS Code: Right-click notebook → "Clear All Outputs"
- Or use Command Palette: "Notebook: Clear All Cell Outputs"

#### Option 3: Fabric Git Integration
- Workspace Settings → Git integration
- Connect to Azure DevOps or GitHub
- Fabric handles the format conversion

### Recommended Workflow

```
1. Create feature branch
   git checkout -b feature/add-color-dimension

2. Develop in VS Code
   - Edit notebooks locally
   - Run on Fabric Spark via extension
   - Test and iterate

3. Clean before commit
   - Clear outputs
   - Or let nbstripout handle it

4. Commit with meaningful message
   git add .
   git commit -m "Add color dimension load with SCD Type 2"

5. Push and create PR
   git push origin feature/add-color-dimension
   # Create PR in GitHub/Azure DevOps

6. After merge, sync to Fabric
   - Pull main to local
   - Publish via Fabric extension
```

### ⚠️ Security Warning
Never commit notebooks containing:
- Connection strings
- API keys or tokens
- PII in sample outputs
- Passwords or secrets

Use environment variables or Key Vault instead.

---

## Keyboard Shortcuts

### Essential VS Code Shortcuts

| Action | Mac | Windows |
|--------|-----|---------|
| Command Palette | `Cmd+Shift+P` | `Ctrl+Shift+P` |
| Quick Open file | `Cmd+P` | `Ctrl+P` |
| Toggle sidebar | `Cmd+B` | `Ctrl+B` |
| Search in files | `Cmd+Shift+F` | `Ctrl+Shift+F` |
| Go to definition | `F12` | `F12` |
| Rename symbol | `F2` | `F2` |
| Format document | `Shift+Option+F` | `Shift+Alt+F` |
| Toggle terminal | `` Ctrl+` `` | `` Ctrl+` `` |

### Notebook Shortcuts

| Action | Mac | Windows |
|--------|-----|---------|
| Run cell | `Shift+Enter` | `Shift+Enter` |
| Run cell, stay | `Ctrl+Enter` | `Ctrl+Enter` |
| Add cell below | `B` (in command mode) | `B` |
| Add cell above | `A` (in command mode) | `A` |
| Delete cell | `DD` (in command mode) | `DD` |
| Convert to Markdown | `M` (in command mode) | `M` |
| Convert to Code | `Y` (in command mode) | `Y` |

---

## Browser vs Desktop

### vscode.dev / github.dev
- **Access:** Just go to vscode.dev or press `.` on any GitHub repo
- **Best for:** Quick edits, Chromebook, locked-down machines, PR reviews
- **Limitations:** No terminal, limited extensions, no local execution

### VS Code Desktop + Fabric Extension
- **Best for:** Daily development, Git workflows, AI assistants, serious work
- **Key advantage:** Edit locally with full VS Code power, execute on Fabric Spark

### ⚠️ Data Residency Warning
**vscode.dev / github.dev** transmit code through GitHub or Azure DevOps servers (often US-based). For enterprise environments with data residency requirements (GDPR, BaFin, etc.):
- Check corporate policy before using for sensitive projects
- Your IT department may block these services
- VS Code Desktop keeps code local until you explicitly push

### Pro Tip
Press `.` (period) on any GitHub repository page to instantly open it in vscode.dev!

---

## Troubleshooting

### "Can't connect to workspace"
1. Check you're signed in: Command Palette → "Azure: Sign In"
2. Verify your account has access to the workspace
3. Try signing out and back in

### "Notebook won't run"
1. Ensure Fabric extension is connected to a workspace
2. Check you have capacity available (CU credits)
3. Look for errors in the Output panel (View → Output → Microsoft Fabric)

### "Git diff shows everything changed"
You probably committed outputs. Solutions:
1. Install nbstripout: `pip install nbstripout && nbstripout --install`
2. Clear outputs before commit
3. Add to `.gitattributes`:
   ```
   *.ipynb filter=nbstripout
   ```

### "IntelliSense not working"
1. Ensure Pylance extension is installed
2. Select the correct Python interpreter (bottom-right of VS Code)
3. For PySpark: You may need a local Spark install for full IntelliSense

---

## Quick Reference: The Development Loop

```
┌─────────────┐     Run ▶️     ┌─────────────┐
│             │ ──────────────▶│             │
│  VS Code    │                │Fabric Spark │
│  (local)    │◀────────────── │  (cloud)    │
│             │    Results     │             │
└─────────────┘                └─────────────┘
       │
       │ Publish 📤
       ▼
┌─────────────┐
│   Fabric    │
│  Workspace  │
└─────────────┘
```

**Remember:** You get local editing comfort with cloud execution power!

---

## Links

- [Fabric VS Code Extension](https://marketplace.visualstudio.com/items?itemName=ms-fabric.fabric)
- [Fabric Git Integration Docs](https://learn.microsoft.com/fabric/cicd/git-integration/intro-to-git-integration)
- [nbstripout](https://github.com/kynan/nbstripout)
- [VS Code Keyboard Shortcuts](https://code.visualstudio.com/shortcuts/keyboard-shortcuts-macos.pdf)
