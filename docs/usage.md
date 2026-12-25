# 富士胶片模拟滤镜包 · Sony ZV-E10 一代

为第一代 Sony ZV-E10（ILCE-ZV-E10）开发的 12 款富士胶片模拟风格滤镜，
包含可导入相机的 `.zplook` 滤镜包、通用 `.cube` LUT 和不用插件的机内参数配方。

> 说明：这是受富士胶片模拟启发的原创色彩近似，不是富士官方数据，
> 与真富士机身直出会有差异。机内导入依赖社区开源插件 ZVE10-Plugin，
> 非索尼官方功能，安装前请备份相机设置并自行评估风险。

## 12 款滤镜

| 滤镜 | 风格 | 适合 |
|---|---|---|
| Provia | 标准、均衡 | 日常、旅行 |
| Velvia | 高饱和、高对比 | 风光、花卉 |
| Astia | 柔和、肤色友好 | 人像 |
| Classic Chrome | 低饱和、纪实感 | 街头、日常 |
| Classic Negative | 硬调、暖高光冷暗部 | 城市、阴天 |
| Pro Neg Hi | 中等对比、克制 | 人像、婚礼 |
| Pro Neg Std | 柔和低对比 | 人像、静物 |
| Eterna | 电影感、低饱和 | 视频、叙事 |
| Nostalgic Negative | 暖黄、怀旧 | 生活记录 |
| Reala Ace | 自然真实、略鲜艳 | 风光、日常 |
| Bleach Bypass | 漂白、高对比低饱和 | 情绪片、街头 |
| Acros | 黑白、细腻影调 | 黑白摄影 |

## 用法一：导入相机（需要 ZVE10-Plugin）

前提：相机已安装社区插件 ZVE10-Plugin（仅一代 ZV-E10，固件 2.02 / 2.03 验证），
项目地址：https://github.com/nolan2628/ZVE10-Plugin
插件本身已内置一批胶片滤镜；本包是另外开发的一套富士风格滤镜，可热导入共存。

1. 把 `Fuji_Film_Simulations.zplook` 拷到 SD 卡根目录的 `/ZVP/` 文件夹
   （没有就新建；也可放 `/PRIVATE/SONY/PRO/LUT/`）。
2. 相机开机，在取景画面从左边缘向右滑，打开滤镜抽屉。
3. 点顶栏类型键 → SD 图标 → 选择本滤镜包导入。
4. 在抽屉里选择滤镜即可实时预览并直出；可用抽屉里的 9 项微调再改强度、对比等。

恢复原厂：拔掉 SD 卡开机即为原厂状态；或在 SD 卡根目录放一个空文件 `ZVP_OFF`
可临时禁用插件，放 `ZVP_UNINSTALL` 可在下次开机时卸载插件。

## 用法二：后期软件（.cube LUT）

`cubes/` 里是 12 个 33 点 `.cube` 文件（sRGB 输入 → sRGB 输出），
可用于 DaVinci Resolve、Premiere Pro、Final Cut Pro、剪映专业版等：
把 LUT 加载到调色节点/调整图层，强度建议 70%–100%。
照片建议用标准/中性风格直出 JPG 或 RAW 转 sRGB 后再套。

## 用法三：不用插件，机内参数直出

ZV-E10 一代没有 Creative Look 和自定义 LUT 导入，拍照用「创意风格」，
视频用「图片配置文件（PP）」。以下参数可直接在相机里设置：

### 拍照（创意风格：对比度 / 饱和度 / 锐度）

| 滤镜 | 创意风格 | 对比 | 饱和 | 锐度 | 白平衡偏移 |
|---|---|---|---|---|---|
| Provia | 标准 | 0 | 0 | 0 | 无 |
| Velvia | 鲜艳 | +2 | +2 | +1 | 无 |
| Astia | 肖像 | -1 | 0 | -1 | A1 |
| Classic Chrome | 标准 | +2 | -2 | 0 | B1 |
| Classic Negative | 标准 | +3 | -1 | 0 | A1, G1 |
| Pro Neg Hi | 肖像 | +1 | -1 | 0 | 无 |
| Pro Neg Std | 肖像 | -1 | -1 | -1 | 无 |
| Eterna | 标准 | -2 | -2 | -1 | B1 |
| Nostalgic Negative | 标准 | 0 | -1 | -1 | A3, M1 |
| Reala Ace | 风景 | +1 | +1 | +1 | 无 |
| Bleach Bypass | 标准 | +3 | -3 | +1 | B1 |
| Acros | 黑白 | +2 | — | +1 | 无 |

白平衡偏移在白平衡设置里按方向键进入 A-B / G-M 网格调整；
DRO（动态范围优化）建议关闭或设为 Lv1，避免冲淡胶片感。
曝光建议比索尼默认低 0.3–0.7 EV，更接近富士影调。

### 视频（图片配置文件 PP，自定义）

以 PP1–PP7 任一空位为基础修改：伽马选 Movie 或 Cine2，
色彩模式选 Pro 或 Cinema，黑色等级 0，饱和度按上表方向增减，
色彩相位 Classic Chrome / Classic Negative 设 +1，
色彩深度：Classic Chrome 红 +1、绿 +2、蓝 -2；Velvia 红 +2、绿 +1、蓝 +1；
细节（Detail）-3 减少数码锐化感。

## 文件清单

- `Fuji_Film_Simulations.zplook` — 相机导入包（12 款）
- `cubes/*.cube` — 12 个通用 LUT
- `preview_contact_sheet.jpg` — 色卡预览对比图
- `make_fuji_cubes.py` — LUT 生成源码，可改参数重新生成
- `looks/*.json` — 训练得到的 ZV-E10 硬件参数配方（含 ΔE 验收指标）

## 开发说明

`.cube` 由 `make_fuji_cubes.py` 以影调曲线 + HSL 分区调整 + 分离色调生成，
再用 ZVE10-Plugin 的离线训练器 `train_zve10_look.py` 拟合为
ZV-E10 原生硬件参数（矩阵 → 伽马 → 系数 → 3D LUT），
经 ΔE 质量门禁验收后用 `pack_zplook.py` 打包。
