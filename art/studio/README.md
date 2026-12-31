# Studio art: Tollhaven

AI-made pictures and 3D models ("Lamplight and salt"), for the cloud sessions to rig, fit and bring into `game/`.

- Pictures: FLUX.2 klein 4B (Apache-2.0). Models: Pixal3D (MIT code and weights; DINOv3 licence on its bundled encoder).
- Models are **not rigged** and are not final game meshes. Characters stand in an A-pose, facing **+Z**, about **0.9 units tall** whatever they are, centred on the origin: scale and place them on import.
- Each `model.glb` is a shrunk copy: about 60k triangles, 2048 JPEG textures, re-unwrapped. The raw Pixal3D files (about 40 MB) are not in the repo.
- Drowned figures have their eyes tinted sea-teal with an emissive texture.
- Scripts are in `_tools/`. The server key is read from `~/.studio-key` and is in none of them.

| Name | Prompt | Seed | Engine | Good and wrong |
|---|---|---|---|---|
| deckhand | A skinny drowned adult sailor from an old harbour town, gaunt hollow cheeks, pale grey-green waterlogged skin, eyes that are solid glowing sea-teal light like little lamps without pupils, a faded striped jersey of navy and off-white stripes with long sleeves pushed up, one bright rust-red knotted neckerchief, ragged rolled trousers of tarred brown canvas with a rope belt, a little seaweed and a few barnacles on the shoulders, thick short dark hair in smooth solid locks with a clear forehead, heavy old sea boots. One character, full body from head to boots, front view facing the camera, A-pose with arms angled down about 45 degrees and a clear gap between arms and body, open relaxed empty hands, eyes open, slightly larger clearly defined eyes. Chunky toy-like game proportions: a very large head one third of the body height, short legs, oversized mitten-like hands and oversized boots, one strong silhouette readable small from above. Stylised 3D game character render, soft even lighting, plain light grey background. | 11 | FLUX.2 klein + Pixal3D (seed 42) | Good: striped jersey, red neckerchief, big head and hands, reads well from above; back and sides hold up. Wrong: proportions lankier than the hand-built figures; eye glow was added afterwards (Pixal3D painted them white); barnacles came out pink; a few rust stains on the forehead. |
