# macOS Migration Guide (Apple Silicon M6 · 16GB / 512GB)

迁移目标：把 Windows 上已验证的 V2.1 工程完整搬到 M6 MacBook Pro（16GB 统一内存 / 512GB 硬盘），并让 Mac 上的 AI 一眼接手。

## 1. 哪些要拷、哪些不要拷

**必须拷贝**：
- `AGENTS.md`、`MIGRATION_MAC.md`、`README.md`、`requirements.txt`、`.gitignore`、`.env.example`
- `pipeline/`（不含 `__pycache__`）
- `assets/`（完整保留，含 22 个 SVG、4 幅公版名画、1 段 MP4 短片、9 个 SFX、6 首 BGM 和 `catalog/*.json`）
- `projects/`（含两期已完成项目）
- `remotion-studio/` 中的 `src/`、`package.json`、`package-lock.json`、`tsconfig.json`、`remotion.config.ts`
- `outputs/`（可选，保留已渲染样片和 `layout_showcase/` 参考图）

**绝对不要拷贝**：
- `remotion-studio/node_modules/` — 内含 Windows 原生二进制（如 `@remotion/compositor-win32-x64-msvc`、`esbuild` win32），Mac 上无法运行，必须在 Mac 重新 `npm install`。
- `remotion-studio/public/` — 每次运行 `run_pipeline.py` 会自动从 `assets/` 和 `projects/` 同步生成，无需拷贝。
- `pipeline/__pycache__/`、`.venv/`、`.DS_Store`、`Thumbs.db`。
- `outputs/*/raw_video.mp4`、`outputs/*/render_props.json` — 可选丢弃以缩小体积（体积约省 80 MB）。

### Windows 打包命令（按需在项目根目录执行）
以下 PowerShell 命令会生成一个干净的迁移压缩包 `stickfigure_mac_migration.zip`（不修改原工程）：
```powershell
$stage = Join-Path $env:TEMP "stickfigure_mac_stage"
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory -Path $stage | Out-Null

# 拷贝根目录文件
Copy-Item AGENTS.md, MIGRATION_MAC.md, README.md, requirements.txt, .gitignore, .env.example -Destination $stage

# 拷贝代码与资产（跳过 node_modules / public / __pycache__ / raw_video）
robocopy assets "$stage\assets" /E /NFL /NDL /NJH /NJS | Out-Null
robocopy projects "$stage\projects" /E /NFL /NDL /NJH /NJS | Out-Null
robocopy pipeline "$stage\pipeline" /E /XD __pycache__ /NFL /NDL /NJH /NJS | Out-Null
robocopy remotion-studio "$stage\remotion-studio" /E /XD node_modules public /NFL /NDL /NJH /NJS | Out-Null
robocopy outputs "$stage\outputs" /E /XF raw_video.mp4 render_props.json /NFL /NDL /NJH /NJS | Out-Null

Compress-Archive -Path "$stage\*" -DestinationPath "stickfigure_mac_migration.zip" -Force
Remove-Item $stage -Recurse -Force
Write-Host "Created stickfigure_mac_migration.zip"
```

## 2. Mac 环境安装（一次性）

打开 Mac 终端，解压进入项目目录后依次执行：

```bash
# 1) 基础依赖（如未安装 Homebrew 先去 brew.sh 安装）
brew install node python@3.13 ffmpeg

# 2) Python 虚拟环境
python3.13 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 3) Remotion 依赖（会下载 macOS arm64 原生二进制）
cd remotion-studio
npm install
# 可选：顺手消除 zod 版本不一致提示
# npx remotion add zod
cd ..

# 4) 如需配置云端 API Key，复制模板后手动填写（不要发在聊天里）
cp .env.example .env
```

说明：`pipeline/` 中 Python 脚本会自动通过 `imageio_ffmpeg.get_ffmpeg_exe()` 获取 FFmpeg，装了 Homebrew `ffmpeg` 也没冲突；以后运行 Python 前先执行 `source .venv/bin/activate`。

## 3. 迁移后快速验收（预计 < 1 分钟）

```bash
source .venv/bin/activate

# 1) 资产索引与两期项目编译校验
python pipeline/scan_assets.py
python pipeline/build_timeline.py --project 20261229_napoleon_bunnies
python pipeline/build_timeline.py --project 20261229_emu_war

# 2) 同步公共资源到 remotion-studio/public（用于 Studio 和 still 验收）
mkdir -p remotion-studio/public
rm -rf remotion-studio/public/assets
cp -R assets remotion-studio/public/assets
cp projects/20261229_napoleon_bunnies/{timeline.json,words.json,voice.wav} remotion-studio/public/

# 3) TypeScript 检查 + 单帧渲染验证
cd remotion-studio
npx tsc --noEmit
npx remotion still src/index.ts LayoutShowcase /tmp/mac_check_timeline.png --frame=45
npx remotion still src/index.ts Thumbnail /tmp/mac_check_thumb.png
```

全部通过后，可用 `npx remotion studio` 打开浏览器预览，或直接跑整条流水线：
```bash
python pipeline/run_pipeline.py --project 20261229_napoleon_bunnies --skip-voice
```

## 4. Apple Silicon M6（16GB / 512GB）本地模型注意事项
- **内存上限**：16GB 为统一内存，macOS 与浏览器大约占用 4~5GB，留给 Metal/GPU 约 10~11GB。
  - **本地语音（推荐主力）**：`Kokoro-82M`（Apache 2.0 免费商用，CPU/MLX 均极快）或轻量情绪 TTS + `mlx-whisper` 词级对齐，16GB 毫无压力。
  - **本地生图**：必须用 4-bit 量化模型（如 `mflux` + `FLUX.1 Schnell --quantize 4`，或 `FLUX.2 Klein 4B`），建议先按 `1024x576` / `1280x720` 生成再放大到 `1920x1080`；批量生图时关闭大内存浏览器标签避免交换内存。
  - **本地 AI 视频**：不建议在 16GB 统一内存上强跑，继续用「静态图 + Ken Burns + 粒子/速度线动态合成 MP4」，仅在关键高潮镜头按需调云端视频 API。
- **硬盘管理（512GB）**：本地语音 + 1 套 4-bit 生图模型权重约占 15~25GB，避免同时囤积多个大模型。
- **字体差异**：`remotion-studio/src/theme.ts` 已补齐 macOS 回退字体（`Helvetica Neue` / `-apple-system` / `Marker Felt`），标题字体若与 Windows `Impact` 有轻微宽度差异，首帧验收时顺手目检 `newspaper_flash` 和 `stat_counter`。

## 5. 迁到 Mac 后发给 AI 的第一句话（直接复制）

```text
请先阅读项目根目录的 AGENTS.md 和 MIGRATION_MAC.md，确认你理解当前 V2.1 架构、11 套版式、资产库现状、真实踩坑点和我的协作习惯。然后帮我执行 MIGRATION_MAC.md 第 3 节的迁移验收检查（不要改动已有项目文件），汇报环境是否就绪，并告诉我下一步建议以及需要我做的事。
```
