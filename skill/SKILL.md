# Sony ZV-E10 一代 · 富士胶片滤镜开发

为第一代 Sony ZV-E10（ILCE-ZV-E10）开发富士胶片模拟风格滤镜。
产出三件套：可导入相机的 `.zplook` 滤镜包、通用 `.cube` LUT、不用插件的机内参数配方。

## 硬规则

- **开发与安装分离**：先把滤镜开发、训练、打包、验证做完并交付；
  是否安装到相机（装 ZVE10-Plugin、拷 SD 卡、上机导入）必须先问用户，
  用户明确同意后才进行。用户说“先不装”就停在交付，不要反复追问。
- 只支持一代 ZV-E10；二代有 Creative Look 和官方用户 LUT，走官方路线，不要套用本技能的插件流程。
- 滤镜是受富士胶片模拟启发的原创近似，不是富士官方数据；对外说明时讲清这一点。
- 机内导入依赖社区开源插件 ZVE10-Plugin（非索尼官方，固件 2.02 / 2.03 验证）。
  涉及相机写入前：确认固件版本、提醒备份设置、说明拔卡可恢复原厂与变砖风险。
  遵守该仓库 AGENTS.md 的护栏（不做一键刷机包、不本地编译给普通用户、
  USB 命令串行执行等），安装时读其 `.agents/skills/zve10-plugin-install/SKILL.md`。

## 已有资产（2026-12-25 开发）

- 工作目录：`~/workspace/fuji-zve10/`
  - `make_fuji_cubes.py` — 12 款滤镜的 .cube 生成源码（影调曲线 + HSL 分区 + 分离色调）
  - `cubes/*.cube` — Provia / Velvia / Astia / Classic Chrome / Classic Negative /
    Pro Neg Hi / Pro Neg Std / Eterna / Nostalgic Negative / Reala Ace / Bleach Bypass / Acros
  - `looks/*.json` — 训练得到的硬件参数配方（含 ΔE 指标）
  - `Fuji_Film_Simulations.zplook` — 打包好的相机导入包
  - `preview_contact_sheet.jpg` — 色卡预览
  - `README.md` — 三种用法与机内参数表
  - `.venv/` — 含 torch CPU 的训练环境
- 插件源码：`~/workspace/zve10-plugin-src/`（nolan2628/ZVE10-Plugin 克隆）
  注意：插件本身已内置一批胶片滤镜（含富士风格），本技能的包是另外开发的一套，
  可热导入共存；不要声称插件没有富士滤镜。

## 开发新滤镜的流程

1. 在 `make_fuji_cubes.py` 的 `LOOKS` 里加参数：contrast、fade、sat、temp、tint、
   shadow_tint、high_tint、band_sat[7]、band_hue[7]（红/橙/黄/绿/青/蓝/品红），
   黑白用 mono + mono_mix。运行脚本生成 33 点 .cube，并检查灰轴不意外偏色。
2. 用 `make_preview.py` 生成色卡预览，目视确认风格方向（饱和、影调、色偏）合理。
3. 训练为相机硬件参数（在插件源码目录运行）：
   `~/workspace/fuji-zve10/.venv/bin/python tools/train_zve10_look.py --cube <cube> --input-space srgb --name <Name> --out <look.json>`
   每款约 1 分钟。验收门禁：monotone 与 hardware_bounds 必须为 True；
   ΔE00 均值一般 ≤2.5，强风格 ≤3.5；量化落差接近 0。
4. 写 manifest.json（id <32 字节、name <64 字节、short <8 字节，每包 ≤64 款），
   打包：`python3 tools/pack_zplook.py bundle manifest.json --out <pack>.zplook`，
   确认输出 OK 并记录款数与大小。
5. 更新 README 与预览图，打 zip 交付（.zplook + cubes + README + 预览），
   说明三种用法，然后问用户是否安装到相机。

## 机内参数配方（不用插件时）

一代拍照用创意风格（标准/鲜艳/肖像/风景/日落/黑白/棕褐，对比/饱和/锐度 ±3），
视频用图片配置文件 PP。完整参数表在 `~/workspace/fuji-zve10/README.md`。
要点：Classic Chrome 用标准 +2/-2/0、白平衡 B1；Velvia 用鲜艳 +2/+2/+1；
Acros 用黑白 +2/—/+1；DRO 关或 Lv1；曝光比默认低 0.3–0.7 EV 更接近富士影调。

## 安装到相机（用户同意后）

1. 先确认：机身是一代 ZV-E10、固件 2.02 或 2.03、电池充足、设置已备份。
2. 若未装 ZVE10-Plugin，按其仓库 install skill 逐步引导（full/lite、语言 zh），
   不做一键包；每步诊断确认后再继续。
3. 把 `.zplook` 拷入 SD 卡 `/ZVP/`（或 `/PRIVATE/SONY/PRO/LUT/`），
   相机取景左滑打开滤镜抽屉 → SD 图标导入 → 选滤镜实拍验证。
4. 恢复方法告知用户：拔卡开机为原厂；SD 根目录空文件 `ZVP_OFF` 禁用、
   `ZVP_UNINSTALL` 下次开机卸载。

## 原厂适配版 v2（2026-12-25）

更接近富士原厂的路线：用 abpy/FujifilmCameraProfiles 的 cube LUT
（源自 Adobe 为富士 X-Trans IV 做的 camera-matching 配置，含 Provia /
Velvia / Astia / Classic Chrome / Classic Negative / Pro Neg Hi/Std /
Eterna / Nostalgic Neg / Reala Ace / Bleach Bypass 共 11 款，无 Acros，
Acros 沿用 v1 自研）。

- 适配脚本：`~/workspace/fuji-zve10/adapt_fuji_original.py`
  源 LUT 期望 linear-contrast 输入、输出 sRGB；索尼 JPEG 是带影调曲线
  的 sRGB，直接套会双重对比。适配 = 输入先做 x^1.35 压平影调，
  再三线性采样源 LUT，重采样为 33 点 .cube（`cubes_v2/`），
  然后照常训练打包（`looks_v2/` → `Fuji_Original_Adapted.zplook`）。
- 版权：源仓库无 LICENSE，派生 LUT 只供个人使用，
  **不要把 cubes_v2 / looks_v2 / zplook 推到公开 GitHub**；
  公开仓库只放适配脚本与说明，让使用者自行下载源 LUT。
- 仍不是富士官方数据，是 Adobe camera-matching 的近似；
  对外说明时讲清来源与个人使用限制。
