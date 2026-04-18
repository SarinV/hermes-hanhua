---
name: pytorch-fsdp
description: 为PyTorch FSDP（全分片数据并行）训练提供专家指导 - 参数分片、混合精度、CPU卸载、FSDP2
version: 1.0.0
author: Orchestra Research
license: MIT
dependencies: [torch>=2.0, transformers]
metadata:
  hermes:
    tags: [分布式训练, PyTorch, FSDP, 数据并行, 分片, 混合精度, CPU卸载, FSDP2, 大规模训练]

---

# PyTorch-FSDP 技能

基于官方文档生成的全面PyTorch FSDP开发辅助。

## 何时使用此技能

此技能应在以下情况下触发：
- 使用PyTorch FSDP进行工作
- 询问PyTorch FSDP功能或API
- 实现PyTorch FSDP解决方案
- 调试PyTorch FSDP代码
- 学习PyTorch FSDP最佳实践

## 快速参考

### 常见模式

**模式1：** 通用Join上下文管理器# 创建于：2025年6月6日 | 最后更新于：2025年6月6日 通用Join上下文管理器便于在不均匀输入上进行分布式训练。本页概述了相关类的API：Join、Joinable和JoinHook。有关教程，请参阅《使用Join上下文管理器进行不均匀输入的分布式训练》。

**模式2：** 分布式通信包 - torch.distributed# 创建于：2017年7月12日 | 最后更新于：2025年9月4日 注意 请参阅PyTorch分布式概述，了解与分布式训练相关的所有功能的简要介绍。

**后端**：torch.distributed支持四个内置后端，每个后端具有不同的功能。下表显示了每个后端可用于CPU或GPU的函数。

**后端选择经验法则**：
- 对于使用CUDA GPU的分布式训练，使用NCCL后端
- 对于使用XPU GPU的分布式训练，使用XCCL后端  
- 对于使用CPU的分布式训练，使用Gloo后端
- 具有InfiniBand互连的GPU主机：使用NCCL
- 具有以太网互连的GPU主机：使用NCCL（性能最佳），遇到问题时使用Gloo作为备用
- 具有InfiniBand互连的CPU主机：如果启用了IP over IB，使用Gloo，否则使用MPI
- 具有以太网互连的CPU主机：使用Gloo

**常见环境变量**：
- 网络接口选择：NCCL_SOCKET_IFNAME, GLOO_SOCKET_IFNAME
- NCCL调试：NCCL_DEBUG=INFO, NCCL_DEBUG_SUBSYS
- 性能调优：NCCL_SOCKET_NTHREADS, NCCL_NSOCKS_PERTHREAD

**基础概念**：
torch.distributed包提供PyTorch支持和通信原语，用于在一台或多台机器上运行的多个计算节点之间的多进程并行。torch.nn.parallel.DistributedDataParallel()基于此功能构建，作为任何PyTorch模型的包装器提供同步分布式训练。

与torch.nn.DataParallel()相比的优势：
1. 每个进程维护自己的优化器并执行完整的优化步骤
2. 不需要参数广播步骤，减少了节点间传输张量的时间
3. 每个进程包含独立的Python解释器，消除了GIL争用
4. 对于大量使用Python运行时的模型（如具有循环层的模型）特别重要

**初始化**：
在调用任何其他方法之前，需要使用torch.distributed.init_process_group()或torch.distributed.device_mesh.init_device_mesh()函数初始化包。

**关键API**：
- torch.distributed.is_available() - 检查分布式包是否可用
- torch.distributed.init_process_group() - 初始化默认分布式进程组
- torch.distributed.device_mesh.init_device_mesh() - 初始化DeviceMesh
- torch.distributed.is_initialized() - 检查默认进程组是否已初始化
- torch.distributed.get_backend() - 获取进程组的后端
- torch.distributed.get_rank() - 获取当前进程在组中的rank
- torch.distributed.get_world_size() - 获取进程组中的进程数

**初始化方法**：
1. TCP初始化：使用'tcp://' URL
2. 共享文件系统初始化：使用'file://' URL  
3. 环境变量初始化：默认方法，使用'env://'

**进程组管理**：
- torch.distributed.new_group() - 创建新的分布式组
- torch.distributed.get_group_rank() - 将全局rank转换为组rank
- torch.distributed.get_global_rank() - 将组rank转换为全局rank
- torch.distributed.get_process_group_ranks() - 获取组关联的所有rank

**DeviceMesh**：
DeviceMesh是管理进程组（或NCCL通信器）的更高级抽象。它允许用户轻松创建节点间和节点内进程组，而无需担心如何为不同的子进程组正确设置rank。

**点对点通信**：
- torch.distributed.send() - 同步发送张量
- torch.distributed.recv() - 同步接收张量
- torch.distributed.isend() - 异步发送张量
- torch.distributed.irecv() - 异步接收张量
- torch.distributed.send_object_list() - 发送可pickle的对象列表
- torch.distributed.recv_object_list() - 接收可pickle的对象列表
- torch.distributed.batch_isend_irecv() - 批量异步发送/接收张量

**集体操作**：
每个集体操作函数支持两种操作模式，取决于async_op标志的设置：
1. 同步操作：默认模式，当async_op设置为False时
2. 异步操作：当async_op设置为True时，返回分布式请求对象

**主要集体函数**：
- torch.distributed.broadcast() - 将张量广播到整个组
- torch.distributed.broadcast_object_list() - 广播可pickle的对象列表
- torch.distributed.all_reduce() - 跨所有机器减少张量数据
- torch.distributed.reduce() - 跨所有机器减少张量数据，只有目标rank接收结果
- torch.distributed.all_gather() - 从整个组收集张量到列表中
- torch.distributed.all_gather_into_tensor() - 将输入张量收集到输出张量中
- torch.distributed.gather() - 从组收集张量到单个进程中
- torch.distributed.scatter() - 将张量列表分散到组中
- torch.distributed.reduce_scatter() - 减少然后分散操作
- torch.distributed.all_to_all() - 每个rank向每个其他rank发送张量
- torch.distributed.all_to_all_single() - 简化版all_to_all
- torch.distributed.barrier() - 同步所有进程

**监控和调试**：
- torch.distributed.monitor() - 监控分布式训练状态
- 各种调试工具和环境变量

**FSDP特定功能**：
- 参数分片：将模型参数分片到多个GPU上
- 混合精度训练：支持fp16/bf16训练
- CPU卸载：将参数和梯度卸载到CPU内存
- 内存优化：减少GPU内存使用
- 扩展效率：支持大规模模型训练

## 资源

### references/
从官方来源提取的组织化文档。这些文件包含：
- 详细解释
- 带有语言注释的代码示例
- 原始文档链接
- 用于快速导航的目录

### scripts/
在此处添加用于常见自动化任务的辅助脚本。

### assets/
在此处添加模板、样板或示例项目。

## 备注

- 此技能是从官方文档自动生成的
- 参考文件保留了源文档的结构和示例
- 代码示例包含语言检测以实现更好的语法高亮
- 快速参考模式是从文档中的常见使用示例中提取的

## 更新

要使用更新的文档刷新此技能：
1. 使用相同配置重新运行爬虫
2. 技能将使用最新信息重新构建