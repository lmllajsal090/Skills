---
name: unreal-level-design
description: Plan, inspect, build, dress, or repair fictional Unreal Engine game levels using existing assets, reference images, modular scene geometry, materials and lighting. Apply when the user requests UE map layout or scene stitching, with evidence-based validation and scoped editor changes.
license: MIT
metadata:
  version: "0.1.0"
---

# Unreal Level Design

目的：在用户指定的 UE 关卡与资源范围内，生成或修复可用、风格一致且可回退的场景。此 Skill 是编辑工作流，不是 MCP 插件，也不会替用户决定玩法。

## 工作方式

- 先确认实际 UE 工程、地图包、编辑器版本、编辑/PIE 状态和可用工具。仅使用有权限的现有 MCP、Editor Python、编辑器工具或界面。不要假设任何工具必定存在。
- 从用户的描述确定模式：**只读诊断**、**规划**、**现有布局修补**、**新建/扩建**。显式指定模板、资产、风格、禁止项和保存范围均优先。
- 只读请求不得写入。明确授权的局部编辑可以自主执行同风格的可逆补齐；不要顺带更改共享资产、蓝图、C++、地图玩法或其他地图。
- 对确实会写入的场景先保存可恢复的基线；确认是否有未保存的用户工作以及 World Partition/外部 Actor 包。未知备份范围或目标不明确时暂停写入。
- 大批量定位、变换、复制、统计和差异检测交给确定性脚本；艺术取舍、结构策划和证据解释由 Agent 负责。切勿将艺术判断写死成任意阈值。
- 需要改变总体布局、删除/替换现有内容、编辑共享材质、引入未授权外部资产、覆盖未保存改动或进行可能耗时/影响全局的构建时，先取得用户确认。已有明确授权的同范围操作不重复询问。
- 保存只限授权关卡包及确有必要的相关包；禁止无差别 Save All。先确认没有意外新增的脏资源。不要在编辑器打开时用文件复制覆盖正在加载的地图。
- 禁止以虚构游戏地编流程设计、复现现实攻击场景或现实传入的危险用途。仅面向合法的虚构游戏环境与一般场景编辑。

## 工作流

1. **确认范围和基线**：读取目标关卡状态、授权与现有改动，备份或计划隔离副本。
2. **资产与场景盘点**：区分关卡实例与资产；采集对象标识、层级/文件夹、变换、网格、碰撞、边界、材质槽、光源参数、缺失字段。记录读到的真实值，不从名称或图片猜测参数。
3. **参考理解**：把图片/描述转成风格、空间关系、可见结构与灯光特征约束；图片不能单独证明物体尺寸、碰撞或材质真实参数。缺图时以现有场景为准。
4. **计划**：先判断是实际资源缺失、错误变换、遮挡、材质/灯光、碰撞、未加载内容还是视角问题；提出最小、可定位、可验证的修改清单。
5. **执行**：优先复制已验证的关卡实例以保留网格、材质和灯光配置。对重复模块使用同一变换规则。明确世界/局部空间，旋转使用命名轴或四元数，保留有意义的负缩放，不猜轴顺序。小批量执行、复查后再扩展。
6. **验证与迭代**：先比较 Actor/资源差异，再做针对目标缺口的空间或碰撞检查，随后从多个实际编辑器视角确认成品。区分碰撞缺失、初始穿透、正常装饰/门框及透明窗口；避免用 AABB 或截图单独证明可通行。发现同类异常先限定范围并复查，不自动扩大到无关业务。
7. **保存与汇报**：只保存用户授权的变更；复查脏包与结果。明确已验证的静态数据、截图、编辑器碰撞、PIE/性能/联机证据分别是什么，以及哪些尚未验证。提供回退位置和修改摘要。

Full stage inputs, outputs, gates and acceptance criteria: [references/WORKFLOW.md](references/WORKFLOW.md).

Editor tool/API discovery, measured observations and failure recovery: [references/EDITOR_ADAPTER.md](references/EDITOR_ADAPTER.md).

For before/after inventory comparison, use the read-only [scripts/compare_snapshots.py](scripts/compare_snapshots.py). See its [contract](scripts/README.md). It is engine-independent; do not run it inside the UE editor unnecessarily.

## Stop conditions

- 项目或地图身份不符、不能读取、不可确认授权、仍有未解释的冲突/脏改动：停写，报告并请求必要输入。
- 工具失败：检查接口、实际世界、输出及先前部分执行结果，重新选择已授权方法；不要盲重放会写入的操作。
- 无法完成某项验收时，仍可交付已经确认的部分，但必须标记未验证或失败，不能以“没有异常提示”代替成功。
