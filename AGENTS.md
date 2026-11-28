# Matterwright repository guidance

This repository distributes two independent modeling skills. Preserve their separate names and package-relative files.

- For architecture, roads, environment materials, and level finishing, read `skills/build-japanese-worlds/SKILL.md`.
- For complete cars, engines, mechanics, interiors, articulation, and vehicle deformation preparation, read `skills/build-complete-cars/SKILL.md`.
- For a shared scene, read `docs/combined-projects.md` and the relevant specialists. Use one canonical scene writer and explicit shared spatial and asset interfaces.
- For repository edits, keep each specialist independently installable. Preserve existing tests, relative links, examples, and evidence limits. Do not imply that instructions, host tests, or mocks establish actual renderer or game-runtime results.

The root README documents installation and migration. Specialist test commands are in the worldbuilding README and `docs/complete-cars.md`. Read only the guides needed for the current decision.

## Public distribution boundary

Keep this public repository focused on reusable skills and clearly fictional, generic examples. Do not include private project or client names, unreleased titles, internal plans, private asset paths, or task-specific production notes unless the user explicitly designates that information for public release. General permission to update or publish a skill does not designate private project context for publication.

Before publishing, inspect the complete staged diff, new files, images and metadata for private context, including material copied from personal skills or task artifacts. Keep project-specific records in the corresponding private project. Use generic examples in public documentation, code, fixtures, commit messages, issues and pull requests.
