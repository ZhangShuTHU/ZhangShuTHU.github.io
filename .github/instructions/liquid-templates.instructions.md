---
applyTo: "**/*.liquid"
---

# Liquid Templates Instructions

## Liquid Template Basics

This al-folio repository uses Liquid templating extensively. When modifying `.liquid` files:

### Key Directories

- `_includes/` – Reusable template components (imported with `{% include %}`)
- `_layouts/` – Page layout templates (specified in frontmatter with `layout: name`)

### Common Liquid Tags in al-folio

- `{% include filename.liquid %}` – Includes template component
- `{% for item in collection %}...{% endfor %}` – Loops
- `{% if condition %}...{% endif %}` – Conditionals
- `{{ variable }}` – Output variable
- `{% assign var = value %}` – Assign variable
- `{% capture %}...{% endcapture %}` – Capture output to variable
- `| date: format` – Date filtering
- `| where: "key", "value"` – Collection filtering

### Site overrides

Local includes are `head.liquid` and `header.liquid`. Publication and CV overrides live in `_layouts/bib.liquid` and `_layouts/cv.liquid`. Inspect the owning gem for other shared components. Follow the [override contract](../../AGENTS.md).

### Prettier Formatting for Liquid

Prettier with `@shopify/prettier-plugin-liquid` enforces formatting:

- Single quotes around strings in Liquid tags
- Consistent spacing
- Indentation with 2 spaces
- Format only the edited templates before accepting checksums

## Common Modification Patterns

### Modifying Site Header/Navigation

- Edit `_includes/header.liquid`
- Add links to navigation array in `_config.yml` (see yaml-configuration.instructions.md)
- Test by viewing site in browser: `docker compose up` → http://localhost:8080

### Adding a New Component Include

1. Create new file in `_includes/mycomponent.liquid`
2. Use Liquid syntax for conditionals, loops, and variable output
3. Call it from templates: `{% include mycomponent.liquid %}`
4. Test: `docker compose up`

### Adjusting Styling with Liquid

- Some SCSS variables can be controlled via Liquid logic
- Avoid mixing complex Liquid with CSS; keep templates focused

## Validation

Follow the [site validation scope](../../AGENTS.md). Check the build for unknown tags, inspect affected pages for layout and missing content, and verify the corresponding override checksums.
