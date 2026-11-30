Eating Animation Unite
======================

Sprite animations for edible and drinkable items — one download, three loaders.

本包包含两个文件，按你的游戏版本选一个：

  mods/
    EatingAnimation-Unite-2.0.0+1.21.1-universal.jar
        用于 Minecraft 1.21.1（也兼容 1.21.2 / 1.21.3）
        同一个 jar 同时支持 Fabric、NeoForge 和 Forge，装哪个加载器都能用，不用挑

  resourcepacks/
    EatingAnimation-Unite-1.21.4plus.zip
        用于 Minecraft 1.21.4 及以上（含 1.21.4 ~ 26.3）
        这是一个资源包，不是模组，放进 resourcepacks/ 后启用即可

为什么分成两种？
----------------
1.21.4 起，Minecraft 把物品模型改成了数据驱动（assets/<ns>/items/*.json），
动画完全可以由资源包表达，不需要任何 Java 代码，也不需要 mixin。
所以 1.21.4+ 用资源包，1.21.1–1.21.3 用模组 —— 两条路走同一个动画效果。

安装
----
1.21.1：
  把 jar 放进 .minecraft/mods/。
    Fabric   : Fabric Loader 0.16+ 与 Fabric API
    NeoForge : 21.1.0 及以上
    Forge    : 52.0 及以上
  启动器选哪个加载器都会加载这个 jar，不需要区分版本。

1.21.4+：
  把 zip 放进 .minecraft/resourcepacks/，在 选项 → 资源包 里启用。
  纯客户端，服务器不需要装。

已知行为
--------
- 吃东西 / 喝药水时，手持、快捷栏、物品栏都会播放三帧动画（0.35 / 0.70 / 0.90）。
- NeoForge 版有配置项 guiFoodAnimation（默认 true），关掉后 GUI 里的物品保持静态，
  改动需要重启游戏。Forge 版暂时没有这个开关。
- 数量堆叠、冷却遮罩、药水颜色按原版规则显示。

兼容模组
--------
内置了 15 个模组的进食/饮用动画素材（Farmer's Delight、Create、Botania 等），
Fabric 与 NeoForge 版会自动启用对应的内置资源包。
Forge 版当前只覆盖原版物品，兼容包还没接上 —— 这是已知缺口，后续版本补。

与上游版本的差异
----------------
上游 1.21.x 的 DrawContextMixin 会把 GUI 里的食物模型强制换回静态模型。
本项目没有包含这段逻辑，因此 GUI 里也会播动画 —— 与 1.21.4+ 的原生行为一致。
这不是移植失误，是一处有意的行为差异，已向上游报告询问原意。

许可与致谢
----------
MIT License，Copyright (c) 2024 theone_ss。
原始模组：https://github.com/Theoness1/EatingAnimation
所有逐帧模型与贴图均来自上游，未作修改。

参考了 1.21.4+ 数据驱动模型的写法：
https://github.com/Fring-BS/Eating-Animation-Fork (MIT)
