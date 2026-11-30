# 构建与验证指引

## 先看这里：两条线现在长什么样

| 模块 | 来源 | 构建配置 |
|---|---|---|
| `fabric/` | 本项目从上游 1.21.1 移植，**已构建通过** | Gradle 8.6 + Loom 1.6-SNAPSHOT |
| `neoforge/` | **你那份实测可用的 1.9.72-neoforge.2 工程**（已并入） | Gradle 9.2.1 + ModDevGradle 2.0.148 + NeoForge 21.1.268 |

两个模块的 mod id 都是 `eatinganimationid`，资源都取 `out/1.21.1/resources` 这一份，
所以合包时同名文件内容一致，不会打架。

## 0. 前置条件

| 需要 | 说明 |
|---|---|
| JDK 21（要含 `javac`） | 这台机器上可用的是 `D:\zulu21.48.17-ca-jdk21.0.10-win_x64\zulu21.48.17-ca-jdk21.0.10-win_x64` |
| Python 3.9+ | 只用于资源生成和合包 |
| Git | 不需要联网拉仓库，但 Gradle 插件要 |

⚠️ 本机 `JAVA_HOME` 是坏的（指向 `.minecraft\runtime\...\bin\java.exe`），直接跑 Gradle 会报
`JAVA_HOME is set to an invalid directory`。脚本会自动绕开，手动跑的话先自己设：

```powershell
$env:JAVA_HOME = 'D:\zulu21.48.17-ca-jdk21.0.10-win_x64\zulu21.48.17-ca-jdk21.0.10-win_x64'
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
```

## 1. 先自检（10 秒）

```powershell
powershell -ExecutionPolicy Bypass -File scripts\check-env.ps1
```

它会告诉你：JDK 21 在哪、Gradle 缓存有没有、三个 Maven 源通不通。
**`maven.neoforged.net` 不通就别指望 NeoForge 能构建**——那是它的依赖源。

## 2. 一键构建（Fabric + NeoForge → 合一个 jar）

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build.ps1
```

| 参数 | 用途 |
|---|---|
| `-Only fabric` | 只构 Fabric（第一次建议先跑这个，快） |
| `-Only neoforge` | 只构 NeoForge |
| `-Retry 2` | 失败重试 2 次（网络抖动时有用） |
| `-NoMerge` | 只构建不合包 |

产物：`dist\EatingAnimation-Unite-2.0.0+1.21.1-universal.jar`
日志：`logs\fabric-build.log`、`logs\neoforge-build.log`

## 3. 手动等价步骤

```powershell
# Fabric
cd fabric
.\gradlew.bat build --stacktrace

# NeoForge
cd ..\neoforge
.\gradlew.bat build --stacktrace

# 合包
cd ..
python tools\merge_jars.py `
  --fabric fabric\build\libs\eating-animation-fabric-2.0.0+1.21.1.jar `
  --neoforge neoforge\build\libs\eating-animation-neoforge-2.0.0+1.21.1.jar `
  --out dist\EatingAnimation-universal.jar `
  --version 2.0.0+1.21.1
```

## 4. 不用构建也能测：1.21.4+ 那条线

B 线是纯资源，已经打好了包：

```powershell
python tools\pack_resourcepack.py --src out\1.21.4\resources --out out\EatingAnimation-Unite-1.21.4plus.zip
```

把 `out\EatingAnimation-Unite-1.21.4plus.zip` 丢进 `.minecraft\resourcepacks\`，
在 1.21.4+ 客户端里启用，吃个苹果就能看效果。**这条路径不依赖 JDK、Gradle、网络。**

## 5. 进游戏怎么验（每格都过一遍）

1. 主菜单不崩，资源包列表里不报红（进游戏按 `F3+T` 重载一次看日志）
2. 手持苹果右键吃：**快捷栏**图标三帧变化（0.35 / 0.70 / 0.90 三档）
3. 打开物品栏吃：格子里的图标应当保持静态（GUI 传的 entity 是 null）
4. 喝药水：液体颜色正确，不是白色
5. 数量 > 1 的堆叠：数字不糊、不闪
6. 带冷却的物品：白色遮罩位置正常
7. 装 Farmer's Delight 时，`apple_pie_slice` 等兼容物品也有动画
8. 专用服务器启动不报 `NoClassDefFoundError`（两个入口都是 client-only）

## 6. 常见错误对照

| 报错 | 原因 | 处理 |
|---|---|---|
| `JAVA_HOME is set to an invalid directory` | 本机 JAVA_HOME 指向 java.exe | 用 build.ps1，或按 §0 手动设 |
| `Unexpected character: '?' @ line 1` | build.gradle 带了 UTF-8 BOM | 存成无 BOM 的 UTF-8（build.ps1 会踩不到，手动改文件时注意） |
| `No matching variant of net.fabricmc:fabric-loom:1.7.x` | loom 1.7 的插件元数据和 Gradle 8.6 对不上 | 用 `1.6-SNAPSHOT`（本机已验证能构建） |
| `Could not resolve net.fabricmc:...` | maven.fabricmc.net 抖动 | 重试；或配镜像 |
| `Could not resolve net.neoforged:...` / 插件找不到 | maven.neoforged.net 连不上 | 挂代理；本机就是这个问题，curl 直接超时 |
| `cannot find symbol: class ItemProperties` | 1.21.1 之后改名/迁移 | 贴给我，按错误改 |
| 游戏启动后 `Mixin ... could not find` | jar 里混进了旧的 mixins.json | 我们已删除，检查 `out\1.21.1\resources` 有没有残留 |
| 资源包红字 `pack_format` | 版本不匹配 | 改 `tools\pack_resourcepack.py` 里的 `PACK_FORMAT` |

## 7. 出问题给我什么

一条命令的完整输出 + 对应日志文件：

```
logs\fabric-build.log
logs\neoforge-build.log
```

不要截图、不要截断——编译器诊断里的第一行 `error:` 才是有效信息。
