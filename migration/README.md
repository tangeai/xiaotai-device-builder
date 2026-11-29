# tirtc-device-builder → xiaotai-device-builder

**此包已永久停止维护。请升级到 [xiaotai-device-builder](https://www.npmjs.com/package/xiaotai-device-builder)。** 旧包的最后一个版本仅用于发布迁移说明。后续功能和修复均在新包发布。

**This package is permanently retired. Upgrade to [xiaotai-device-builder](https://www.npmjs.com/package/xiaotai-device-builder).** The final version of the old package provides this migration notice. All future features and fixes ship under the new name.

## 安装 / Install

使用 npx 时，将脚本和 CI 中的命令更新为 / Update npx commands in scripts and CI:

```sh
npx --yes xiaotai-device-builder@latest --version
```

全局安装用户运行 / For global installations:

```sh
npm install --global xiaotai-device-builder@latest
xiaotai-device-builder --version
npm uninstall --global tirtc-device-builder
```

## 重新安装 Skill / Reinstall your Skills

按需运行以下命令，沿用原来的客户端和安装目录选项。新会话中使用表内的新调用名，确认可用后移除对应的旧 Skill 目录。已有工具链继续使用 `~/.tirtc-device-builder`。

Run the commands for the Skills you use, keeping your previous client and installation directory options. Start a new session and verify the new invocation names before removing the corresponding old Skill directories. The managed toolchain continues to use `~/.tirtc-device-builder`.

| 旧调用名 / Previous | 新调用名 / New | 安装 / Install |
|---|---|---|
| `$tirtc-esp32-builder` | `$xiaotai-esp32-builder` | `npx --yes xiaotai-device-builder@latest install esp32` |
| `$tirtc-beken-builder` | `$xiaotai-beken-builder` | `npx --yes xiaotai-device-builder@latest install beken` |
| `$tirtc-project-docs` | `$xiaotai-project-docs` | `npx --yes xiaotai-device-builder@latest install docs` |

[项目文档 / Project documentation](https://github.com/tangeai/xiaotai-device-builder#readme)
