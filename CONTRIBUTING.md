# Contributing

Open an Issue before adding a new chip platform so the Skill name, SDK source, redistribution boundary, board evidence, and acceptance levels are explicit.

Keep platform workflows in separate directories under `skills/`. A platform Skill owns its toolchain and board adapter rules; ThingConnect H5, AI, identity, session, and TiRTC protocol behavior remains in the upstream repository.

Before submitting changes, run:

```bash
npm ci --ignore-scripts
npm test
npm pack --dry-run
```

Do not commit precompiled SDK archives, firmware binaries, credentials, private board packages, copyrighted vendor documentation without redistribution permission, or user media.

## npm 迁移发布 / npm cutover

首次发布新包时，使用有发布权限的账号，或为新包配置指向 `tangeai/xiaotai-device-builder` 的 Trusted Publisher。先验证新包可从公共 registry 安装并运行，再由旧包维护者为全部历史版本设置以下双语提示。保留已发布的版本，永久停止向旧名发版。

For the first release under the new name, publish with an authorized account or configure a trusted publisher for the new package and renamed repository. Verify a public install before a maintainer of the old package deprecates every version with the bilingual notice below. Keep historical versions available and publish future releases exclusively under the new name.

```sh
npm view xiaotai-device-builder@latest version --registry=https://registry.npmjs.org/
npx --yes --registry=https://registry.npmjs.org/ xiaotai-device-builder@latest list
npm deprecate 'tirtc-device-builder@*' '旧包已永久停止维护，请升级到 xiaotai-device-builder。 Permanently retired. Upgrade to xiaotai-device-builder.' --registry=https://registry.npmjs.org/
npm view tirtc-device-builder@latest deprecated --registry=https://registry.npmjs.org/
```
