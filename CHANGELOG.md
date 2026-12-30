# 版本记录

[首页](README.md) · [使用与回退](docs/guide.md) · [全部发行版](https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases)

## [HFL v0.6.0](https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases/tag/v0.6.0) · 首个图形发行版

- Fedora 45 RPM、便携只读程序和 GTK 图形界面。区分本次加载状态、文件核对结果与兼容性。
- 新装时按本机原厂表构建独立修补项；新增 GRUB 菜单显示设置、同版默认项、独立更新和撤销。
- 经确认可保留两套内核和模块，重新核验后选择旧版或改回原厂。首次使用需要主动确认，不会自动把旧归档列为稳定版。
- 兼容符合条件的 HONOR 0.5.0 替换试用与插件恢复。修补载荷没有变化。**独立安装不会接管后续内核更新。**
- `0.6.0-10.fc45` 可覆盖升级先前的 `0.6.0-*.trial.fc45`。升级工具不等于修改启动设置。详见[验证范围](docs/validation.md)。

## 历史命令行版本

这些版本使用不同的部署前提，**不是安装 HFL 的前置步骤**。现有旧版环境请保留回退项，按对应发行说明核实，不要串用安装器。

| 版本 | 当时的适用范围 |
| --- | --- |
| [v0.5.0](https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases/tag/v0.5.0) | 已验证 FAN01 环境；原生 ACPI 风扇只读监测与内核更新插件 |
| [v0.4.4](https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases/tag/v0.4.4) | 7.3.10；GPIO 18 唤醒过滤 |
| [v0.4.2](https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases/tag/v0.4.2) | 7.3.9；手选独立启动项 |
| [v0.4.2-pre.1](https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases/tag/v0.4.2-pre.1) | 7.3.8；预发布验证 |
