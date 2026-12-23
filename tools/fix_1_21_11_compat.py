#!/usr/bin/env python3
"""Apply small Yarn/Fabric 1.21.11 source-compatibility fixes to THE IMMORTAL."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: fix_1_21_11_compat.py <project-root>")

root = Path(sys.argv[1]).resolve()
src = root / "src"
if not (src / "main/java/com/theimmortal").is_dir():
    raise SystemExit(f"not a THE IMMORTAL source root: {root}")

# Yarn 1.21.11 renamed Entity.velocityModified to velocityDirty.
updated_files = []
for path in src.rglob("*.java"):
    text = path.read_text(encoding="utf-8")
    updated = text.replace("velocityModified", "velocityDirty")
    if updated != text:
        path.write_text(updated, encoding="utf-8")
        updated_files.append(path.relative_to(root).as_posix())

# In 1.21.11 the MannequinEntity profile/hide/immovable setters are private.
# A small subclass can set the protected PROFILE tracked data and keep the
# decoy immobile without access to those private mutators.
decoys = src / "main/java/com/theimmortal/ability/Decoys.java"
text = decoys.read_text(encoding="utf-8")
old_block = """\t\tMannequinEntity m = EntityType.MANNEQUIN.create(world, SpawnReason.EVENT);
\t\tif (m == null) {
\t\t\treturn null;
\t\t}
\t\tm.setMannequinProfile(ProfileComponent.ofStatic(p.getGameProfile()));
\t\tm.setHideDescription(true);
\t\tm.setImmovable(true);
"""
new_block = """\t\tDecoyMannequin m = new DecoyMannequin(world);
\t\tm.applyPlayerProfile(ProfileComponent.ofStatic(p.getGameProfile()));
"""
if old_block in text:
    text = text.replace(old_block, new_block, 1)
elif "DecoyMannequin m = new DecoyMannequin(world);" not in text:
    raise SystemExit("could not locate the expected MannequinEntity setup in Decoys.java")

if "import net.minecraft.text.Text;" not in text:
    text = text.replace(
        "import net.minecraft.server.world.ServerWorld;\n",
        "import net.minecraft.server.world.ServerWorld;\nimport net.minecraft.text.Text;\n",
        1,
    )
text = text.replace("import net.minecraft.entity.EntityType;\n", "")
text = text.replace("import net.minecraft.entity.SpawnReason;\n", "")

nested = """\n\t/** A vanilla mannequin configured through the protected tracked profile data. */
\tprivate static final class DecoyMannequin extends MannequinEntity {
\t\tprivate DecoyMannequin(ServerWorld world) {
\t\t\tsuper(world);
\t\t}

\t\tprivate void applyPlayerProfile(ProfileComponent profile) {
\t\t\tgetDataTracker().set(PROFILE, profile);
\t\t}

\t\t@Override
\t\tprotected boolean isImmobile() {
\t\t\treturn true;
\t\t}

\t\t@Override
\t\tprotected Text getDescription() {
\t\t\treturn null;
\t\t}
\t}
"""
if "private static final class DecoyMannequin" not in text:
    idx = text.rfind("\n}")
    if idx < 0:
        raise SystemExit("could not locate end of Decoys.java")
    text = text[:idx] + nested + text[idx:]

decoys.write_text(text, encoding="utf-8")
print(f"Updated velocity sync field in {len(updated_files)} source file(s).")
print("Updated Decoys.java for the 1.21.11 MannequinEntity API.")
