# 与上游的差异

记录所有有意偏离上游 `8dc8b78b` 的行为，方便日后跟版本时知道哪些是我们改的。

---

## 1. 不注入 GUI 渲染逻辑（删除 `DrawContextMixin`）

**上游行为**：`DrawContextMixin` 在 `DrawContext#drawItem` 里把食物模型无条件换成基础模型：

```java
BakedModel itemBakedModel = stack.contains(FOOD)
        ? models.getModel(stack)                            // 无条件返回基础模型
        : currentItemBakedModel.getOverrides().apply(...);  // 死代码，永不执行
```

**我们的行为**：不注入。GUI 走原版 `getModel` 的 override 解析，动画模型自然生效。

**为什么这不算“修 bug”**：上游这处代码三条证据都指向“不是移植失真”——分支显式、只挡 GUI、
谓词仍在为第一人称服务。它是一处有意识的行为偏离，所以要按偏离管理：

- 单独 commit，标 `feat(gui)`，不能混进移植批次；
- 验收要覆盖快捷栏三帧、数量/冷却遮罩、物品栏静态；
- 已计划向上游提 issue（附死三元截图），由上游决定是否收编。

> **2026-11-30 实测修正**：1.21.4+ 线（纯资源）在 **26.3** 上验证通过后，实际情况是
> **物品栏和手持都会播动画**——1.21.4 的物品模型定义在 GUI 上下文里也拿得到实体，
> `using_item` / `use_duration` 照常求值。所以早先“物品栏应保持静态”的预期是错的，
> 现在的行为与 Fring-BS fork 一致。详见 `docs/VERIFIED.md`。

**顺带的好处**：该 mixin 在 1.21.4 起必然静默失效（`ItemRenderer#getModel` 入口被
`ItemStackRenderState` 取代），早删早省事；也让 1.21.1 线的 NeoForge 移植不再需要任何 mixin。

**残余风险**：上游若本意是“吃东西时快捷栏图标不要变成咬过的样子”，我们等于把这个保护关掉了。
用户觉得刺眼时，唯一的补救是 config 开关（待实现）。

---

## 2. 资源层按版本线分叉

| 线 | 目录 | 说明 |
|---|---|---|
| A（≤1.21.3） | `models/item/*.json` 的 `overrides` | 上游原样 |
| B（≥1.21.4） | `items/*.json` 的物品模型定义 | `tools/gen_item_definitions.py` 生成 |

生成规则（与上游谓词一一对应）：

- `predicate.eating/drinking == 1` → `minecraft:condition` / `minecraft:using_item`
- `predicate.eat/drink = 0.35/0.70/0.90` → `minecraft:range_dispatch` / `minecraft:use_duration`，`scale = 1/30`
- 药水额外补 `minecraft:potion` tint（`default = -13083194`），否则液体无色

数量与 fork 独立实现的结果一致（43 原版 + 271 兼容 = 314）。

---

## 3. 兼容资源包改为合并进主资源树（待做）

上游把模组兼容模型放在内置资源包 `supporteatinganimation` 里，默认启用。
我们计划直接并进主 `assets/`，去掉两个加载器各自的“注册内置包”代码：

- 好处：不再依赖 `ResourceManagerHelper` / `AddPackFindersEvent` 两套 API，减少版本兼容面；
- 代价：用户无法单独关掉兼容动画（后续用 config 补）。

B 线（1.21.4+）目前仍以独立资源包形式存在，等合并脚本写好后一起改。
