# ZV-E10 富士胶片模拟滤镜

为第一代 Sony ZV-E10（ILCE-ZV-E10）开发的富士胶片模拟风格滤镜，包含一个 Muse 技能、
12 款滤镜的生成源码、训练得到的相机硬件参数，以及不用插件的机内参数配方。

> 说明：这些滤镜是受富士胶片模拟启发的原创近似，不是富士官方数据；
> Sony、Fujifilm 等名称仅用于说明风格来源。

## 12 款滤镜

| 滤镜 | 风格 |
| --- | --- |
| Provia | 标准、自然，通用 |
| Velvia | 高饱和风光 |
| Astia | 柔和人像 |
| Classic Chrome | 低饱和纪实、冷青影调 |
| Classic Negative | 高对比、怀旧负片 |
| Pro Neg Hi | 人像、影调偏硬 |
| Pro Neg Std | 人像、影调柔和 |
| Eterna | 低饱和电影感 |
| Nostalgic Negative | 暖调怀旧 |
| Reala Ace | 自然真实、略带胶片感 |
| Bleach Bypass | 银盐漂白、低饱和硬影调 |
| Acros | 黑白 |

全部 12 款已拟合为 ZV-E10 硬件参数并通过验收（单调性与硬件边界合格，
ΔE00 均值 0.27–2.06）。

## 仓库结构

```text
skill/          Muse 技能（SKILL.md + skill.yaml）
src/            滤镜生成源码
  make_fuji_cubes.py   生成 12 款 33 点 .cube LUT（sRGB → sRGB）
  make_preview.py      生成色卡预览图
filters/
  manifest.json        .zplook 打包清单
  looks/*.json         训练得到的相机硬件参数配方
docs/
  usage.md             三种用法与机内参数表
```

二进制成品（`Fuji_Film_Simulations.zplook` 相机导入包、预览图）不在仓库内，
可用下面的流程自行生成，或从本地成品包取用。

## 三种用法

### 1. 机内使用（需社区插件）

一代 ZV-E10 官方不支持导入 LUT。机内使用依赖社区开源插件
[ZVE10-Plugin](https://github.com/nolan2628/ZVE10-Plugin)（非索尼官方，
在固件 2.02 / 2.03 上验证；拔卡开机即恢复原厂）。
把生成的 `.zplook` 拷入 SD 卡 `/ZVP/`，在相机滤镜抽屉中导入即可。
安装前请备份相机设置，并自行评估风险。

### 2. 后期 LUT

运行 `python3 src/make_fuji_cubes.py` 生成 `.cube` 文件，
可用于 DaVinci Resolve、Premiere Pro、Final Cut Pro、剪映等。

### 3. 机内参数配方（不用插件）

拍照用创意风格、视频用图片配置文件，参数表见 [docs/usage.md](docs/usage.md)。
要点：曝光比默认低 0.3–0.7 EV、DRO 关或 Lv1，更接近富士影调。

## 重新生成与打包

```bash
# 1. 生成 .cube
python3 src/make_fuji_cubes.py

# 2. 训练为相机硬件参数（需克隆 ZVE10-Plugin 并准备 torch CPU 环境）
python tools/train_zve10_look.py --cube <cube> --input-space srgb \
  --name <Name> --out filters/looks/<look>.json

# 3. 打包 .zplook
python3 tools/pack_zplook.py bundle filters/manifest.json \
  --out Fuji_Film_Simulations.zplook
```

完整开发流程、验收门禁与安装护栏见 [skill/SKILL.md](skill/SKILL.md)。

## 注意事项

- 仅针对一代 ZV-E10；二代请用官方 Creative Look 与用户 LUT。
- 开发与安装分离：是否安装到相机由使用者决定。
- 社区插件为非官方实验性软件，安装前备份设置，风险自担。

## 原厂适配版 v2

更接近富士原厂的路线：使用源自 Adobe camera-matching 配置的富士
胶片模拟 LUT（abpy/FujifilmCameraProfiles，X-Trans IV），经
`src/adapt_fuji_original.py` 适配索尼 sRGB JPEG 输入
（x^1.35 影调压平 + 三线性重采样为 33 点 .cube），再训练打包为
`.zplook` 导入 ZVE10-Plugin。

源 LUT 无开源许可证，本仓库不分发派生 LUT；请自行从源仓库下载
`cube lut/*_sRGB.cube`，运行适配脚本生成，个人使用。
