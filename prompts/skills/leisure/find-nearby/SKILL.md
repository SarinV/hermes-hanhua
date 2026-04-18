---
name: find-nearby
description: 使用 OpenStreetMap 查找附近地点（餐厅、咖啡馆、酒吧、药店等）。支持坐标、地址、城市、邮政编码或 Telegram 位置标记。无需 API 密钥。
version: 1.0.0
metadata:
  hermes:
    tags: [location, maps, nearby, places, restaurants, local]
    related_skills: []
---

# 查找附近 — 本地地点发现

查找任何位置附近的餐厅、咖啡馆、酒吧、药店和其他地点。使用 OpenStreetMap（免费，无需 API 密钥）。支持：

- **坐标** 来自 Telegram 位置标记（对话中的纬度/经度）
- **地址**（"靠近 123 Main St, Springfield"）
- **城市**（"奥斯汀市中心的餐厅"）
- **邮政编码**（"90210 附近的药店"）
- **地标**（"时代广场附近的咖啡馆"）

## 快速参考

```bash
# 通过坐标（来自 Telegram 位置标记或用户提供）
python3 SKILL_DIR/scripts/find_nearby.py --lat <LAT> --lon <LON> --type restaurant --radius 1500

# 通过地址、城市或地标（自动地理编码）
python3 SKILL_DIR/scripts/find_nearby.py --near "Times Square, New York" --type cafe

# 多个地点类型
python3 SKILL_DIR/scripts/find_nearby.py --near "downtown austin" --type restaurant --type bar --limit 10

# JSON 输出
python3 SKILL_DIR/scripts/find_nearby.py --near "90210" --type pharmacy --json
```

### 参数

| 标志 | 描述 | 默认值 |
|------|-------------|---------|
| `--lat`, `--lon` | 精确坐标 | — |
| `--near` | 地址、城市、邮政编码或地标（地理编码） | — |
| `--type` | 地点类型（可重复用于多个类型） | restaurant |
| `--radius` | 搜索半径（米） | 1500 |
| `--limit` | 最大结果数 | 15 |
| `--json` | 机器可读的 JSON 输出 | off |

### 常见地点类型

`restaurant`, `cafe`, `bar`, `pub`, `fast_food`, `pharmacy`, `hospital`, `bank`, `atm`, `fuel`, `parking`, `supermarket`, `convenience`, `hotel`

## 工作流程

1. **获取位置**。查找来自 Telegram 标记的坐标（`latitude: ... / longitude: ...`），或向用户询问地址/城市/邮政编码。

2. **询问偏好**（仅当未明确说明时）：地点类型、愿意前往的距离、任何具体要求（菜系、"现在营业"等）。

3. **运行脚本** 并带上适当的标志。如果需要以编程方式处理结果，请使用 `--json`。

4. **呈现结果**，包括名称、距离和 Google 地图链接。如果用户询问营业时间或"现在营业"，请检查结果中的 `hours` 字段 — 如果缺失或不明确，请使用 `web_search` 进行验证。

5. **对于导航**，使用结果中的 `directions_url`，或构建：`https://www.google.com/maps/dir/?api=1&origin=<LAT>,<LON>&destination=<LAT>,<LON>`

## 提示

- 如果结果稀少，请扩大半径（1500 → 3000米）
- 对于"现在营业"请求：检查结果中的 `hours` 字段，使用 `web_search` 交叉验证准确性，因为 OSM 的营业时间信息可能不完整
- 单独的邮政编码在全球范围内可能具有歧义 — 如果结果看起来不正确，请提示用户提供国家/州信息
- 该脚本使用社区维护的 OpenStreetMap 数据；覆盖范围因地区而异
