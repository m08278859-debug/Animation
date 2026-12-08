# Steve vs Alex — procedural 3D animation

This project builds a Minecraft-inspired block-style fight scene in Blender with Python. No AI video generation is used.

## Render on GitHub
1. Open **Actions**.
2. Choose **Render animation**.
3. Click **Run workflow**.
4. When the job finishes, download the `steve-vs-alex-mp4` artifact.

The first version is a short procedural animation preview. The hosted runner renders on CPU, so render time varies.

## Local render
Install Blender 3.6+ with FFmpeg, then run:
```bash
blender -b -t 4 --python animation/steve_vs_alex.py
```

Output: `steve_vs_alex.mp4`. The fighters are original block-style fan designs using Steve/Alex-inspired colors; official skin files are not bundled.
