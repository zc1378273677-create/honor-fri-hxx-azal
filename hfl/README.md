# HFL · 源码与构建

[安装或升级工具](../README.md#安装或升级图形工具) · [使用与回退](../docs/guide.md) · [验证范围](../docs/validation.md) · [组件声明](notices/NOTICE.md)

HFL 使用 Python、GTK 4 和 libadwaita。桌面与 CLI 共享检查逻辑；只有 RPM 安装的图形工具可以请求写入。仓库的历史实验脚本不是当前安装入口。

## 只检出当前版本

```sh
git clone --depth 1 --filter=blob:none --sparse --branch v0.6.0 https://github.com/zc1378273677-create/honor-fri-hxx-azal.git hfl-0.6.0 &&
cd hfl-0.6.0 && git sparse-checkout set hfl docs
```

以下命令都从含 `hfl/` 的项目根目录运行。使用普通用户，不要以 root 运行测试或构建。标准构建不读取 `/boot`，不需要旧插件、系统固件转储或联网获取修补内容。

```sh
python3 -B -m hfl compare
python3 -I -B -m unittest discover -s hfl/tests -t .
bash hfl/packaging/build.sh
(cd hfl/dist/v0.6.0 && sha256sum -c SHA256SUMS && ./hfl --version)
```

- Fedora 45 构建依赖：Python 3.11+、`rpm-build`、`desktop-file-utils`、GNU tar、gzip、cpio。RPM 运行时依赖见 [spec](packaging/honor-fix-linux.spec)。图形界面需要 GTK ≥ 4.18、libadwaita ≥ 1.7 和 PyGObject。无需 `pip`。
- 归档测试依赖 Fedora 的 `dracut`、`cpio`、`util-linux` 等工具；私有图形测试还需要 `gtk4-broadwayd` 与 D-Bus。缺少相关工具或历史样本时部分测试会跳过。不要为跑测试采集或提交本机固件。
- `python3 -B -m hfl gui --build` 提供同一构建流程的图形入口。构建输出包括二进制 RPM、SRPM、便携程序、对比 JSON、ZIP 和校验清单，不会自动安装。独立重建时 RPM 头、归档时间等可能不同，请比较安装文件而不是要求 RPM 摘要相同。
- 公开构建校验已记录的 [0.5.0 对比](comparison.json)，不会声称重新测过硬件。维护者显式选择 `--verify-reference` 时才在隔离环境重测指定历史输入；这些输入不进入发行包。普通用户不需要这个选项。

## 代码入口

| 关注点 | 入口 |
| --- | --- |
| 只读检测与证据 | [probe](probe.py) · [live](live.py) · [dashboard](dashboard.py) · [catalog](catalog.py) |
| 机型和修补 | [FRI-H56](profiles/fri-h56.toml) · [ACPI](acpi.py) · [载荷生成](patch.py) · [BLS](bls.py) |
| 单次授权与写入 | [repair](repair.py) · [Fedora](fedora.py) · [文件事务](entries.py) · [参数](persistence.py) |
| 更新和恢复 | [0.5.0 替换](replacement.py) · [启动选择](startup.py) · [稳定版](stable.py) · [DNF5 保留规则](retention.py) |
| 界面和回归 | [图形界面](gui.py) · [测试](tests/) · [构建脚本](packaging/build.sh) |

仓库未声明统一的项目许可证。FRIFAN01 源码按原有 `GPL-2.0-only` 提供，见[声明](notices/NOTICE.md)和[许可证全文](notices/COPYING.GPL-2.0)。
