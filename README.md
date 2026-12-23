# THE IMMORTAL — Fabric build workspace

This repository is prepared for **Minecraft Java 1.21.11**, **Fabric**, and **Java 21**, using the build settings from the supplied THE IMMORTAL source project.

## Where to upload the source

Preserve the folder structure from the source archive:

- Main Java files: `src/main/java/`
- Client Java files: `src/client/java/`
- Main resources (fabric.mod.json, assets, sounds, textures): `src/main/resources/`
- Client resources (client mixin config): `src/client/resources/`

In particular, the supplied source's Java package begins at `com/theimmortal/`. Do not flatten the package folders or put Java files in the repository root.

## Build

The GitHub Actions workflow builds the project on each push and pull request. It runs:

```bash
gradle build
```

The remapped mod JAR is expected under `build/libs/`. The workflow uploads JAR files as a downloadable Actions artifact.

## Important

This is a prepared build workspace, not a claim that the source compiles. The first build will be the real compatibility test; compiler errors will be fixed against the actual source and Minecraft mappings.
