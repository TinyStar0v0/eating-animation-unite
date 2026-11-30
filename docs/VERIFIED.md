# 实测记录

记谁在什么环境上验过什么，避免“以为验过”。

| 日期 | 对象 | 环境 | 结果 | 备注 |
|---|---|---|---|---|
| 2026-11-30 | 上游基线 `8dc8b78b`（Fabric 原版） | JDK 21.0.10 / Gradle 8.6 / Windows 11 | `clean compileJava` **BUILD SUCCESSFUL**（6m13s，热缓存 52s） | 复现材料：`build-report-8dc8b78b-*.zip` |
| 2026-11-30 | A 线 Fabric 产物 `eating-animation-fabric-2.0.0+1.21.1.jar` | 同上 | `gradlew build` **BUILD SUCCESSFUL**（4m44s），jar 1.05 MB / 2305 条目 | 含 `EatingAnimationFabric.class`、`EatingMath.class` |
| 2026-11-30 | B 线资源包 `EatingAnimation-Unite-1.21.4plus.zip` | **26.3 客户端** | **通过**：物品栏、快捷栏、手持都播三帧动画 | 用户实测 |
| 2026-11-30 | A 线 NeoForge 模块（并入的 MDK 工程） | Gradle 9.2.1 + MDG 2.0.148 + NeoForge 21.1.268 | `gradlew build` **BUILD SUCCESSFUL**，jar 1.02 MB | 你那份 `source.zip` 原样并入 |
| 2026-11-30 | **universal jar** 合并产物 | — | 2222 条目，989 KB，zip 完整性 OK；`fabric.mod.json` + `neoforge.mods.toml` + 两侧入口类齐全，**无同名冲突** | 未进游戏实测 |
| 2026-11-30 | **universal jar 进游戏** | NeoForge 21.1.268 + Fabric Loader 0.20.1 | **两条腿都加载成功**，动画正常 | 用户实测；一个 jar 双加载器成立 |
| 2026-11-30 | universal jar（放宽依赖范围后重建） | **NeoForge 21.1.220 / 21.1.268** | **均通过** | 修复前 21.1.219 因精确版本锁被拒 |
| 2026-11-30 | 更名 **Eating Animation Unite** | — | 显示名与产物名已统一；mod id 保持 `eatinganimationid` | 配置文件名、存档、依赖声明都不变 |
| 2026-11-30 | **Forge 1.21.1 模块**（新增） | ForgeGradle 6.0.24 + Forge 52.1.21 + Gradle 8.6 | `gradlew build` **BUILD SUCCESSFUL**，jar 1.06 MB | 三加载器合包 2226 条目 |
| 2026-11-30 | **universal jar 进 Forge** | **Forge 52.1.21** | **通过**：无 ResourcePackInfo 警告，动画正常 | 修掉 reobf + 根 pack.mcmeta 之后 |

## 已知缺口

- **Forge 版没有接兼容资源包**：内置包注册用的是 NeoForge 的 `AddPackFindersEvent`，
  Forge 1.21.1 的等價 API 还没接，所以 Forge 版当前只覆盖原版物品。
  Fabric/NeoForge 版的兼容包是正常的。
- Forge 版没有 `guiFoodAnimation` 配置开关（那是 NeoForge 的 `ModelEvent` 实现）。

## Forge 首次启动崩溃：reobf（已修）

`crash-2026-11-30_20.45.13-client.txt`：

```
java.lang.NoSuchFieldError: Class net.minecraft.core.registries.BuiltInRegistries
  does not have member field 'net.minecraft.core.DefaultedRegistry f_257033_'
    at dev.eatinganimation.forge.client.ClientPredicates.register(ClientPredicates.java:30)
```

原因：ForgeGradle 6 默认还会把类**重混淆到 SRG**（`f_257033_`），
但 **Forge 1.21+ 运行时用的是官方名**，于是字段找不到。

修复（`forge/build.gradle`）：

```groovy
tasks.matching { it.name == 'reobfJar' }.configureEach { enabled = false }
```

验证方式：直接数 class 字节里的符号——修复前 `f_257033_` 出现 1 次、`ITEM` 0 次；
修复后反过来。这条对 1.21.1 及以后的 Forge 模块都适用。

## Forge 报“未能加载有效的 ResourcePackInfo”（已修）

Forge 会把每个模组 jar 当成一个资源包来加载。如果 jar 根目录没有 `pack.mcmeta`，
它会报：

```
未能为文件 Mod File: ...universal.jar 加载有效的 ResourcePackInfo
```

这条警告的后果不是“看着碍眼”——**资源包的模型和贴图全都不会加载**，动画自然也没有。
Fabric/NeoForge 对缺失的 pack.mcmeta 是宽容的，所以只有 Forge 暴露了这个问题。

修复：在共享资源根 `out/1.21.1/resources/pack.mcmeta` 放一份：

```json
{"pack": {"pack_format": 34, "supported_formats": [34, 45], "description": "Eating Animation Unite resources"}}
```

（1.21.1–1.21.3 的资源包格式是 34；46 才是 1.21.4。）

## 一次误报

`21.1.219` 实例的崩溃报告（`crash-2026-03-31_19.48.56-fml.txt`）与本模组无关：

- 报告里唯一的问题是 `advanced_ae` 缺 `geckolib`，全文 0 次提到 `eatinganimation`；
- 报告时间是 **2026-03-31**，比本模组存在的时间早八个月；
- 那个实例的 `mods/` 目录当时整排 `.disabled`，包括 GeckoLib 和我们自己的 jar。

结论：那是旧报告，不是这次的回归。

## 21.1.219 启动失败的真正原因（两件事叠在一起）

`logs/latest.log` 的报错：

```
Missing or unsupported mandatory dependencies:
	Mod ID: 'neoforge',  Requested by: 'ferritecore',     Expected: '[21.1.218,)', Actual: '[MISSING]'
	Mod ID: 'minecraft', Requested by: 'ferritecore',     Expected: '[1.21.1,1.22)', Actual: '[MISSING]'
	Mod ID: 'neoforge',  Requested by: 'eatinganimationid', Expected: '[21.1.268,21.1.268]', Actual: '[MISSING]'
	Mod ID: 'minecraft', Requested by: 'eatinganimationid', Expected: '[1.21.1,1.21.1]', Actual: '[MISSING]'
```

**第一件是我们的锅**：MDK 模板把 `versionRange` 写成了 `[${neo_version}]` = `[21.1.268]`，
这是**精确匹配**，装到 21.1.219 必然被判不满足。已改成：

- `neoforge`: `[21.1.0,)`
- `minecraft`: `[1.21.1,1.21.2)`

**第二件是那个实例自己的问题**：`FerriteCore` 也报同样的 `[MISSING]`，而它的范围明明满足。
查下来 `D:\原版MC\libraries\net\neoforged\neoforge\` 里只有 `21.1.268`、`26.2.0.95`、`26.3.0.118`，
**没有 21.1.219**；版本 json 的 libraries 段里也压根没有 `net.neoforged:neoforge:21.1.219` 这一条。
也就是说这个实例的 NeoForge 库是缺的（大概率是从别的版本复制/改名来的），任何模组在它上面都会报 `[MISSING]`。

## 从实测里改掉的假设

- ❌ 旧的“物品栏应保持静态”写错了。1.21.4+ 的物品模型定义在 GUI 上下文里也拿得到实体，
  `using_item` 与 `use_duration` 照常求值，所以物品栏同样播动画，与 fork 行为一致。
- ✅ 也反证了删 mixin 的决定是对的：不需要任何注入，GUI 动画自然就有了。
- ✅ “一个 jar 同时被两个加载器认”不是纸上设计：合并后的产物里两套元数据、两套入口类同时存在，
  互不引用，合包时没有产生任何同名冲突。

## 还没验的

- universal jar 丢进 1.21.1 的 Fabric 实例和 NeoForge 实例各跑一次（这是最后一步）。
- 数量堆叠、冷却遮罩、药水液体色、兼容模组（Farmer's Delight 等）在 26.3 上的表现。
- 1.21.3 那一格（A 线资源应当通用，但没有专门测）。
