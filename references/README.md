# Upstream reference snapshots

Shallow, Git-ignored source snapshots used for Phase 1 architecture research. They are not installed into ComfyUI and are not runtime dependencies. Refresh deliberately and re-review license/workflow changes before reuse.

| Repository | Snapshot commit | Reviewed areas |
|---|---|---|
| [ComfyUI-Music-to-Video](https://github.com/GeekatplayStudio/ComfyUI-Music-to-Video) | `0482233d865c23e888e3046c592c40cf61fd5c57` | MIT license, node implementation, declared dependencies, all-in-one and modular workflow graphs, checkpoint/resume outputs |
| [VocaVid](https://github.com/Edakuban/VocaVid) | `fa62f02b371af1575678ae01edddefadf83fd3c7` | AGPL-3.0 license, app/project structure, workflow JSON inventory, local state and resumable review workflow |
| [ComfyUI-OneShotMV](https://github.com/VisualFrisson/ComfyUI-OneShotMV) | `1528e3ae071936b1f02d9311e1e5450d5d9ac308` | MIT code license, Director/quality-control nodes, example workflows, Python requirements and model manifests |
| [MuseTalk](https://github.com/TMElyralab/MuseTalk) | `2536eaf06b85f775d8e04b7fd81bf6699155a58d` | MIT code license, installation instructions, requirements and inference implementation |
| [LatentSync](https://github.com/bytedance/LatentSync) | `a229c3948406bc2cf6eaf4873e662e70c6a04746` | Apache-2.0 license, setup script, inference implementation and pinned requirements |
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | `7c78b5641ab2d6cb7f7766a183a8a43a59de0a8b` | Phase 1 runtime checkout; install instructions and launch behavior |

The snapshot directories are excluded by `.gitignore`; commit hashes above preserve provenance without tracking duplicate source trees.
