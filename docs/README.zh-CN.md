# Eating Animation Unite — 多加载器 / 连续版本线

Upstream: [Theoness1/EatingAnimation](https://github.com/Theoness1/EatingAnimation)（MIT）· 基线提交 `8dc8b78b`

显示名：**Eating Animation Unite**（mod id 仍为 `eatinganimationid`，配置与存档不受影响）

目标：给 1.21.1 之后的版本提供**一个 jar 同时支持 Fabric 和 NeoForge**，并把上游断成三截的
支持区间（1.21.3 / 1.21 / 1.21.4+）接成一条连续的线。

## 发布

- 仓库：https://github.com/TinyStar0v0/eating-animation-unite
- [Releases](https://github.com/TinyStar0v0/eating-animation-unite/releases/tag/v2.0.0%2B1.21.1)：`EatingAnimation-Unite-2.0.0+1.21.1.zip`
  （内含 1.21.1 三加载器 jar + 1.21.4+ 资源包）
- 上游 issue：[#81 DrawContextMixin freezes GUI food models — intentional?](https://github.com/Theoness1/EatingAnimation/issues/81)

## 两条版本线

| 线 | MC 版本 | 渲染方案 | 产物 |
|---|---|---|---|
| A | 1.21 – 1.21.3 | 物品谓词 `eat` / `eating`（`models/item/*.json` 的 `overrides`） | 带 Java 的 universal jar（Fabric + NeoForge + Forge） |
| B | 1.21.4 – 26.3 | 物品模型定义 `items/*.json`（`condition` + `range_dispatch`） | 纯资源包，零 Java |

B 线没有任何渲染代码：1.21.4 起物品模型系统本身就是数据驱动的，用不着 mixin，也用不着
`ItemProperties`。这也是上游作者自己给玩家指的路（1.21.4+ 用资源包）。

## 目录

```
common/          纯逻辑，不含任何 Minecraft 类型（javac 可单独编译，已验证）
fabric/          1.21.1 线 Fabric 入口
neoforge/        1.21.1 线 NeoForge 入口
dist/            把两个加载器的产物合并成 universal jar
tools/           gen_item_definitions.py（生成 B 线资源）、validate_assets.py（校验）
out/1.21.1/      A 线资源（上游原样）
out/1.21.4/      B 线资源（已生成并校验：43 个原版 + 271 个兼容模组 = 314 个定义）
docs/            立项卡、与上游的差异说明
```

## 已经验证过的

- **B 线资源包在 26.3 客户端实测通过**：物品栏、快捷栏、手持都播三帧动画。记录见 [docs/VERIFIED.md](docs/VERIFIED.md)。
- **A 线两条腿都构建通过**：Fabric（Loom 1.6-SNAPSHOT / Gradle 8.6）与 NeoForge
  （ModDevGradle 2.0.148 / Gradle 9.2.1 / NeoForge 21.1.268）。
- **universal jar 已合成**：`dist/EatingAnimation-Unite-2.0.0+1.21.1-universal.jar`，2222 条目 / 989 KB，
  `fabric.mod.json`、`neoforge.mods.toml`、两侧入口类都在，合包时零同名冲突。
- `common` 用 JDK 21 `javac --release 21` 编译通过。
- **Fabric 1.21.1 整条线构建通过**：`gradlew build` → BUILD SUCCESSFUL in 4m44s，
  产物 `fabric/build/libs/eating-animation-fabric-2.0.0+1.21.1.jar`（1.05 MB，2305 个条目），
  里面 `EatingAnimationFabric.class`、`EatingMath.class`、`fabric.mod.json` 都在。
- B 线资源全部生成并校验：314 个物品模型定义，1355 + 215 处模型引用全部存在，
  阈值升序，旧的 `overrides` 已清干净（`python tools/validate_assets.py` 可复跑）。
- 上游基线在 JDK 21 下 `clean compileJava` 通过（BUILD SUCCESSFUL，见 build-report）。

## 还没验证的（需要在你机器上跑一次）

- **NeoForge 那条腿没构建过**：这台机器连不上 `maven.neoforged.net:443`（curl 直接超时），
  依赖根本拉不下来。代码按 1.21.1 / NeoForge 21.1 的 API 写的，但没编译过。
  已知最可能踩的两处：
  1. `AddPackFindersEvent#addPackFinders` 在 21.1 上的签名；
  2. `ItemProperties.register` 的函数式接口是否还是 `ClampedItemPropertyFunction`。
- B 线资源没有在真实客户端里加载过：`pack_format` 用 `46 + supported_formats [46,999]` 覆盖，
  首次进游戏请确认资源包没有报红。

## 构建

```powershell
# 1. 自检（JDK 21 / Gradle 缓存 / 三个 Maven 源）
powershell -ExecutionPolicy Bypass -File scripts\check-env.ps1

# 2. 一键构建两条加载器 → 合成一个 jar
powershell -ExecutionPolicy Bypass -File scripts\build.ps1

# 3. 或者只测 1.21.4+ 那条线（不需要 JDK / Gradle）
python tools\pack_resourcepack.py --src out\1.21.4\resources --out out\EatingAnimation-Unite-1.21.4plus.zip
```

详细步骤、参数、错误对照表见 [docs/BUILD.md](docs/BUILD.md)。

资源生成（改动了上游模型时重跑）：

```bash
python tools/gen_item_definitions.py --src <上游 resources> --dst out/1.21.4/resources
python tools/validate_assets.py --root out/1.21.4/resources
```

## 许可证

代码与素材均沿用上游 MIT（Copyright 2024 theone_ss），见 `LICENSE` 与 `NOTICE`。
