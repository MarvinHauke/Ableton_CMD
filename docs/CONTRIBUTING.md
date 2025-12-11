# Contributing to Documentation

This guide explains how to work with the documentation for Ableton CMD.

## Documentation Structure

All documentation is written in Markdown and located in the `docs/` directory:

```
docs/
├── index.md               # Main documentation page
├── QUICK_START.md         # Getting started guide
├── AUTOCOMPLETE_GUIDE.md  # Autocompletion guide
└── AST_TESTING_GUIDE.md   # AST integration guide
```

## Local Development

### Preview Documentation Locally

```bash
# Install MkDocs (if not already installed)
pip install mkdocs-material pymdown-extensions

# Serve documentation with live reload
mkdocs serve

# Open http://127.0.0.1:8000 in your browser
```

The documentation will auto-reload when you save changes to any `.md` file.

### Build Documentation

```bash
# Build static site
mkdocs build

# Output will be in site/ directory
```

## Deployment

Documentation is automatically deployed to GitHub Pages when you push to `main`.

### Automatic Deployment (Recommended)

The GitHub Action (`.github/workflows/docs.yml`) automatically deploys documentation when:

1. You push changes to `main` branch
2. Changes are in `docs/`, `mkdocs.yml`, or the workflow file itself

**Just commit and push - deployment is automatic!**

```bash
git add docs/
git commit -m "docs: update documentation"
git push origin main
```

GitHub Actions will:
- Build the MkDocs site
- Deploy to the `gh-pages` branch
- Make it available at: `https://yourusername.github.io/Ableton_CMD/`

### Manual Deployment

You can also manually deploy:

```bash
# Deploy to GitHub Pages
mkdocs gh-deploy
```

This will:
1. Build the documentation
2. Push to the `gh-pages` branch
3. Update the live site

## First-Time Setup

If this is the first time deploying, you need to enable GitHub Pages:

1. Go to your repository on GitHub
2. Click **Settings** → **Pages**
3. Under **Source**, select:
   - Branch: `gh-pages`
   - Folder: `/ (root)`
4. Click **Save**

The site will be available at `https://yourusername.github.io/Ableton_CMD/` in a few minutes.

## Writing Documentation

### Adding a New Page

1. Create a new `.md` file in `docs/`
2. Add it to `mkdocs.yml` under `nav:`

Example:

```yaml
nav:
  - Home: index.md
  - Your New Page: your-page.md
```

### Markdown Features

MkDocs Material supports many markdown extensions:

#### Code Blocks

```python
def hello():
    print("Hello, world!")
```

#### Admonitions

```markdown
!!! note
    This is a note

!!! warning
    This is a warning

!!! tip
    This is a tip
```

#### Tabs

```markdown
=== "Python"
    ```python
    print("Hello")
    ```

=== "JavaScript"
    ```javascript
    console.log("Hello")
    ```
```

#### Tables

```markdown
| Column 1 | Column 2 |
|----------|----------|
| Value 1  | Value 2  |
```

### Best Practices

1. **Keep it Simple**: Write clear, concise documentation
2. **Use Examples**: Show code examples whenever possible
3. **Link Between Pages**: Cross-reference related documentation
4. **Test Links**: Make sure all links work before committing
5. **Preview Locally**: Always preview with `mkdocs serve` before pushing

## Configuration

The site is configured in `mkdocs.yml`:

- **Site Info**: Name, description, URL
- **Theme**: Material theme with dark/light mode
- **Navigation**: Page structure and ordering
- **Features**: Search, tabs, code copy, etc.
- **Markdown Extensions**: Syntax highlighting, admonitions, tabs

## Troubleshooting

### Build Warnings

If you see warnings about broken links:

```
WARNING - A reference to 'page.md#anchor' is included but not found
```

Check that:
1. The file exists in `docs/`
2. The anchor (heading) exists in that file
3. The link is formatted correctly

### Preview Not Working

If `mkdocs serve` doesn't work:

```bash
# Reinstall dependencies
pip install --upgrade mkdocs-material pymdown-extensions

# Try again
mkdocs serve
```

### Deployment Failed

Check the GitHub Actions tab in your repository:
1. Click **Actions**
2. Find the failed workflow
3. Click on it to see the error logs

Common issues:
- Broken links in markdown
- Missing files referenced in `mkdocs.yml`
- Invalid YAML syntax in `mkdocs.yml`

## Resources

- [MkDocs Documentation](https://www.mkdocs.org/)
- [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/)
- [Markdown Guide](https://www.markdownguide.org/)
