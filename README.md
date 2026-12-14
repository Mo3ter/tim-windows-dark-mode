# TIM Dark Mode | TIM 深色模式

一个实验性的 Windows TIM 深色模式项目。脚本处理本机 TIM 资源和部分绘制逻辑，让界面以深色背景和浅色文字显示；不同界面的适配仍不完整。

## 怎么实现

- 解包 TIM 的 `.rdb` 资源，修改主题颜色、控件的 `.gmd` 颜色属性和背景图片，再按原清单重新打包。
- 对 `arkGraphic.dll` 和 `GF.dll` 中已定位的绘制路径应用二进制补丁，处理资源配置无法覆盖的黑色文字。
- 安装脚本替换本地资源、处理皮肤缓存并重启 TIM；保留原始文件可用于还原。

另有独立的输入文字颜色补丁，以及针对特定环境中图片、收藏表情路径异常的 Frida 启动器。它们不是基础深色模式的必需部分，适用版本也不同。

## 使用

基础方案针对 **TIM 3.5.0.22149**，需要 Windows、PowerShell 5 或以上、Python 3 和 Pillow。将下面的路径改为实际安装目录：

```powershell
python -m pip install Pillow
$timDir = 'C:\software\TIM'
.\build.ps1 -TimDir $timDir -Backup
.\build.ps1 -TimDir $timDir -Install
```

还原基础资源和引擎 DLL：

```powershell
.\build.ps1 -TimDir $timDir -Rollback
```

请保留原始备份。安装会关闭并重新启动 TIM；独立输入文字补丁需要单独还原。TIM 更新后需要重新验证，其他版本不要直接套用。

## 可选的 TIM 控件查询兼容补丁

仅适用于已验证的 TIM 3.5.1.22172 深色版 GF.dll。仅当界面自动化工具读取控件后出现周期性卡顿，且可以接受下述限制时使用。基础构建不会自动启用此项。

**读屏和自动化工具可能无法识别 TIM 内部聊天控件。** 补丁让 GF 对客户端区域使用默认辅助功能处理路径，持续生效，不区分请求来源。它会修改本机 DLL，无法保留厂商原始签名。无需后台服务，不改 Windows 设置。依赖读屏的用户请勿启用。

先正常退出 TIM，再根据需要单独执行对应命令。将安装目录改为实际路径。

```powershell
$timDir = 'C:\software\TIM'
# 检查当前版本和状态
python tools/tim_accessibility.py --tim-dir $timDir status
# 启用并保留 GF.dll.before-msaa-fallback
python tools/tim_accessibility.py --tim-dir $timDir apply
# 如需恢复到此前的深色版，单独运行下行
# python tools/tim_accessibility.py --tim-dir $timDir restore
```

更新 TIM、重新构建或还原基础深色补丁前，请先还原此项。遇到文件校验失败应停止，不要跳过校验。详见[测试记录](docs/TRAPS.md)。

## 更多说明

- [资源格式与颜色路径](docs/FORMATS.md)
- [输入文字补丁（TIM 3.4.8.22124）](docs/INPUT-WHITE.md)
- [图片和收藏表情路径修复（TIM 3.4.8.22124）](docs/PASTE-PATH.md)
- [排查注意事项](docs/TRAPS.md)

本项目不是腾讯官方项目，不包含 TIM 安装包、原始 DLL 或资源素材。代码采用 [MIT 许可证](LICENSE)。
