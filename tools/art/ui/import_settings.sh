#!/bin/sh
# How Godot is to keep the interface's pictures: icons and portraits packed small and with smaller
# copies for small sizes, signs drawn larger than they are written. Run once after adding files
# (and importing them), then import again. From the repo root.
cd game/assets/ui || exit 1
for f in icons/*.import portraits/*.import art/*.import; do
	[ -f "$f" ] && sed -i 's/^compress\/mode=.*/compress\/mode=1/; s/^compress\/lossy_quality=.*/compress\/lossy_quality=0.88/; s/^mipmaps\/generate=.*/mipmaps\/generate=true/' "$f"
done
for f in glyphs/*.import; do
	sed -i 's/^svg\/scale=.*/svg\/scale=1.5/; s/^mipmaps\/generate=.*/mipmaps\/generate=true/' "$f"
done
