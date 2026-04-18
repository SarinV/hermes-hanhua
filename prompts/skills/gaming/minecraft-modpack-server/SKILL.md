---
name: minecraft-modpack-server
description: 从 CurseForge/Modrinth 服务器包 zip 文件设置模组化 Minecraft 服务器。涵盖 NeoForge/Forge 安装、Java 版本、JVM 调优、防火墙、局域网配置、备份和启动脚本。
tags: [minecraft, gaming, server, neoforge, forge, modpack]
---

# Minecraft 模组包服务器设置

## 何时使用
- 用户想要从服务器包 zip 文件设置模组化 Minecraft 服务器
- 用户需要 NeoForge/Forge 服务器配置帮助
- 用户询问 Minecraft 服务器性能调优或备份

## 首先收集用户偏好
在开始设置之前，询问用户：
- **服务器名称 / MOTD** — 在服务器列表中显示什么？
- **种子** — 特定种子还是随机？
- **难度** — 和平 / 简单 / 普通 / 困难？
- **游戏模式** — 生存 / 创造 / 冒险？
- **在线模式** — true（Mojang 认证，正版账户）或 false（局域网/破解版友好）？
- **玩家数量** — 预计多少玩家？（影响 RAM 和视距调优）
- **RAM 分配** — 或者让代理根据模组数量和可用 RAM 决定？
- **视距 / 模拟距离** — 或者让代理根据玩家数量和硬件选择？
- **PvP** — 开启还是关闭？
- **白名单** — 开放服务器还是仅限白名单？
- **备份** — 需要自动备份吗？频率如何？

如果用户不关心，使用合理的默认值，但在生成配置之前始终询问。

## 步骤

### 1. 下载并检查包
```bash
mkdir -p ~/minecraft-server
cd ~/minecraft-server
wget -O serverpack.zip "<URL>"
unzip -o serverpack.zip -d server
ls server/
```
查找：`startserver.sh`、安装程序 jar（neoforge/forge）、`user_jvm_args.txt`、`mods/` 文件夹。
检查脚本以确定：模组加载器类型、版本和所需的 Java 版本。

### 2. 安装 Java
- Minecraft 1.21+ → Java 21: `sudo apt install openjdk-21-jre-headless`
- Minecraft 1.18-1.20 → Java 17: `sudo apt install openjdk-17-jre-headless`
- Minecraft 1.16 及以下 → Java 8: `sudo apt install openjdk-8-jre-headless`
- 验证：`java -version`

### 3. 安装模组加载器
大多数服务器包包含安装脚本。使用 INSTALL_ONLY 环境变量安装而不启动：
```bash
cd ~/minecraft-server/server
ATM10_INSTALL_ONLY=true bash startserver.sh
# 或者对于通用 Forge 包：
# java -jar forge-*-installer.jar --installServer
```
这会下载库、修补服务器 jar 等。

### 4. 接受 EULA
```bash
echo "eula=true" > ~/minecraft-server/server/eula.txt
```

### 5. 配置 server.properties
模组化/局域网的关键设置：
```properties
motd=\u00a7b\u00a7l服务器名称 \u00a7r\u00a78| \u00a7a模组包名称
server-port=25565
online-mode=true          # false 用于无需 Mojang 认证的局域网
enforce-secure-profile=true  # 与 online-mode 匹配
difficulty=hard            # 大多数模组包围绕困难难度平衡
allow-flight=true          # 模组化必需（飞行坐骑/物品）
spawn-protection=0         # 允许每个人在出生点建造
max-tick-time=180000       # 模组化服务器需要更长的 tick 超时
enable-command-block=true
```

性能设置（根据硬件调整）：
```properties
# 2 名玩家，性能强大的机器：
view-distance=16
simulation-distance=10

# 4-6 名玩家，中等性能机器：
view-distance=10
simulation-distance=6

# 8+ 名玩家或较弱硬件：
view-distance=8
simulation-distance=4
```

### 6. 调优 JVM 参数 (user_jvm_args.txt)
根据玩家数量和模组数量调整 RAM。模组化经验法则：
- 100-200 个模组：6-12GB
- 200-350+ 个模组：12-24GB
- 为操作系统/其他任务保留至少 8GB 空闲内存

```
-Xms12G
-Xmx24G
-XX:+UseG1GC
-XX:+ParallelRefProcEnabled
-XX:MaxGCPauseMillis=200
-XX:+UnlockExperimentalVMOptions
-XX:+DisableExplicitGC
-XX:+AlwaysPreTouch
-XX:G1NewSizePercent=30
-XX:G1MaxNewSizePercent=40
-XX:G1HeapRegionSize=8M
-XX:G1ReservePercent=20
-XX:G1HeapWastePercent=5
-XX:G1MixedGCCountTarget=4
-XX:InitiatingHeapOccupancyPercent=15
-XX:G1MixedGCLiveThresholdPercent=90
-XX:G1RSetUpdatingPauseTimePercent=5
-XX:SurvivorRatio=32
-XX:+PerfDisableSharedMem
-XX:MaxTenuringThreshold=1
```

### 7. 打开防火墙
```bash
sudo ufw allow 25565/tcp comment "Minecraft Server"
```
检查：`sudo ufw status | grep 25565`

### 8. 创建启动脚本
```bash
cat > ~/start-minecraft.sh << 'EOF'
#!/bin/bash
cd ~/minecraft-server/server
java @user_jvm_args.txt @libraries/net/neoforged/neoforge/<VERSION>/unix_args.txt nogui
EOF
chmod +x ~/start-minecraft.sh
```
注意：对于 Forge（非 NeoForge），参数文件路径不同。检查 `startserver.sh` 获取确切路径。

### 9. 设置自动备份
创建备份脚本：
```bash
cat > ~/minecraft-server/backup.sh << 'SCRIPT'
#!/bin/bash
SERVER_DIR="$HOME/minecraft-server/server"
BACKUP_DIR="$HOME/minecraft-server/backups"
WORLD_DIR="$SERVER_DIR/world"
MAX_BACKUPS=24
mkdir -p "$BACKUP_DIR"
[ ! -d "$WORLD_DIR" ] && echo "[BACKUP] 没有世界文件夹" && exit 0
TIMESTAMP=$(date +%Y-%m-%d_%H-%M-%S)
BACKUP_FILE="$BACKUP_DIR/world_${TIMESTAMP}.tar.gz"
echo "[BACKUP] 开始于 $(date)"
tar -czf "$BACKUP_FILE" -C "$SERVER_DIR" world
SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
echo "[BACKUP] 已保存：$BACKUP_FILE ($SIZE)"
BACKUP_COUNT=$(ls -1t "$BACKUP_DIR"/world_*.tar.gz 2>/dev/null | wc -l)
if [ "$BACKUP_COUNT" -gt "$MAX_BACKUPS" ]; then
    REMOVE=$((BACKUP_COUNT - MAX_BACKUPS))
    ls -1t "$BACKUP_DIR"/world_*.tar.gz | tail -n "$REMOVE" | xargs rm -f
    echo "[BACKUP] 清理了 $REMOVE 个旧备份"
fi
echo "[BACKUP] 完成于 $(date)"
SCRIPT
chmod +x ~/minecraft-server/backup.sh
```

添加每小时定时任务：
```bash
(crontab -l 2>/dev/null | grep -v "minecraft/backup.sh"; echo "0 * * * * $HOME/minecraft-server/backup.sh >> $HOME/minecraft-server/backups/backup.log 2>&1") | crontab -
```

## 常见问题
- **始终** 为模组化设置 `allow-flight=true` — 否则带有喷气背包/飞行功能的模组会踢出玩家
- `max-tick-time=180000` 或更高 — 模组化服务器在世界生成期间通常有较长的 tick
- 首次启动**很慢**（大型包需要几分钟）— 不要惊慌
- 首次启动时的 "Can't keep up!" 警告是正常的，初始区块生成后会稳定
- 如果 online-mode=false，也要设置 enforce-secure-profile=false，否则客户端会被拒绝
- 包的 startserver.sh 通常有自动重启循环 — 创建一个没有它的干净启动脚本
- 删除 world/ 文件夹以使用新种子重新生成
- 一些包有控制行为的环境变量（例如，ATM10 使用 ATM10_JAVA、ATM10_RESTART、ATM10_INSTALL_ONLY）

## 验证
- `pgrep -fa neoforge` 或 `pgrep -fa minecraft` 检查是否运行
- 检查日志：`tail -f ~/minecraft-server/server/logs/latest.log`
- 在日志中查找 "Done (Xs)!" = 服务器已就绪
- 测试连接：玩家在多人游戏中添加服务器 IP
