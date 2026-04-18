---
name: polymarket
description: 查询Polymarket预测市场数据——搜索市场、获取价格、订单簿和价格历史。通过公共REST API只读访问，无需API密钥。
version: 1.0.0
author: Hermes Agent + Teknium
tags: [polymarket, prediction-markets, market-data, trading]
---

# Polymarket — 预测市场数据

使用Polymarket的公共REST API查询预测市场数据。
所有端点均为只读访问，无需任何身份验证。

完整端点参考及curl示例请参见 `references/api-endpoints.md`。

## 何时使用

- 用户询问预测市场、投注赔率或事件概率
- 用户想知道"X发生的概率是多少？"
- 用户特别询问Polymarket相关信息
- 用户需要市场价格、订单簿数据或价格历史
- 用户要求监控或跟踪预测市场动态

## 关键概念

- **事件**包含一个或多个**市场**（1对多关系）
- **市场**是二元结果，Yes/No价格在0.00到1.00之间
- 价格即概率：价格0.65表示市场认为有65%的可能性
- `outcomePrices`字段：JSON编码的数组，如`["0.80", "0.20"]`
- `clobTokenIds`字段：两个代币ID的JSON编码数组[Yes, No]，用于价格/订单簿查询
- `conditionId`字段：十六进制字符串，用于价格历史查询
- 交易量以USDC（美元）为单位

## 三个公共API

1. **Gamma API** 位于 `gamma-api.polymarket.com` —— 发现、搜索、浏览
2. **CLOB API** 位于 `clob.polymarket.com` —— 实时价格、订单簿、历史数据
3. **Data API** 位于 `data-api.polymarket.com` —— 交易、未平仓合约

## 典型工作流程

当用户询问预测市场赔率时：

1. **搜索**：使用Gamma API的public-search端点进行查询
2. **解析**：提取响应中的事件及其嵌套市场
3. **呈现**：显示市场问题、当前价格（百分比形式）和交易量
4. **深入分析**：如有需要，使用clobTokenIds获取订单簿，使用conditionId获取历史数据

## 结果呈现

为便于阅读，将价格格式化为百分比：
- outcomePrices `["0.652", "0.348"]` 转换为 "Yes: 65.2%, No: 34.8%"
- 始终显示市场问题和概率
- 在可用时包含交易量

示例：`"X会发生吗？" — Yes: 65.2% ($120万交易量)`

## 解析双重编码字段

Gamma API返回的`outcomePrices`、`outcomes`和`clobTokenIds`字段是JSON字符串
嵌套在JSON响应中（双重编码）。使用Python处理时，需使用
`json.loads(market['outcomePrices'])`来解析实际数组。

## 速率限制

较为宽松——正常使用不太可能达到限制：
- Gamma：每10秒4,000个请求（通用）
- CLOB：每10秒9,000个请求（通用）
- Data：每10秒1,000个请求（通用）

## 限制

- 此技能为只读——不支持进行交易
- 交易需要基于钱包的加密货币身份验证（EIP-712签名）
- 某些新市场可能没有价格历史数据
- 交易有地理限制，但只读数据全球可访问