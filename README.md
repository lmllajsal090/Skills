# Skills

A collection of reusable AI agent skills. Each skill is a self-contained folder in the Agent Skills format.

个人 AI Agent Skills 合集：每个技能保持独立的 SKILL.md、参考资料和必要的辅助脚本，便于按需安装和跨项目复用。

## Catalog

| Skill | Version | Purpose |
| --- | --- | --- |
| [unreal-level-design](skills/unreal-level-design/SKILL.md) | 0.1.0 | Evidence-driven Unreal Engine level planning, modular scene assembly, repair and verification. |

The Unreal skill's standalone development repository is [Unreal-Level-Design-Skill](https://github.com/lmllajsal090/Unreal-Level-Design-Skill). The collection contains an installable snapshot; the standalone repository maintains the implementation, worked examples and tests.

## Usage

Copy or install the desired skill folder into the skills directory supported by your agent. For example, copy `skills/unreal-level-design` into your configured Agent Skills directory, then invoke the skill with an authorized Unreal Editor connection.

Each skill documents its prerequisites, limitations and verification scope. An installed skill does not grant authorization to change projects or external services.

## License

MIT. Individual skill folders include their license. No Unreal project files, marketplace assets or private project dumps are included.
