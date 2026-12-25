# SkyPhone Lab

**[Lab 118 source](https://github.com/Wj-119/skydive-ios/tree/lab/118-cellular-wip) · Work in progress. No on-device test yet.** The unsigned iOS build and automated tests passed. We have no successful fresh connection with cellular data on throughout and no Wi-Fi joined.

**[Lab 110 source](https://github.com/Wj-119/skydive-ios/tree/lab/110-manual-5g) · One successful manual trial.** We established local control with cellular data off, then restored 5G before starting voice. [Compare the two source trees](https://github.com/Wj-119/skydive-ios/compare/6f702c500a66f593a1d51ed07500777612b65745...4f3297474d0d12f7729c5dd40005b957aa4356e2).

**[Lab 118 源码](https://github.com/Wj-119/skydive-ios/tree/lab/118-cellular-wip) · 实验中，尚未进行真机测试。** 无签名 iOS 构建和自动化测试已通过。未接入 Wi-Fi 且全程开启蜂窝数据时，新建配对连接仍无成功记录。

**[Lab 110 源码](https://github.com/Wj-119/skydive-ios/tree/lab/110-manual-5g) · 手动分步启动有一次真机成功记录。** 先关蜂窝数据建立本机控制，再恢复 5G 并启动语音。[对照两版源码](https://github.com/Wj-119/skydive-ios/compare/6f702c500a66f593a1d51ed07500777612b65745...4f3297474d0d12f7729c5dd40005b957aa4356e2)。

> **Lab 112 status.** We have no successful end-to-end Shortcuts test for Lab 112. Lab 111 introduced the actions. The local 112 draft retains them and adds a separate one-tap experiment without Shortcuts. Neither automation has been verified on device. The successful 5G result used **manual steps in Lab 110**.
>
> **Lab 112 的快捷指令尚未验证成功。** 快捷指令从 Lab 111 加入，112 的本地草稿保留了这些动作。112 另有免快捷指令的一键启动实验，也尚未验证。已确认成功的是 **Lab 110 手动关闭蜂窝数据、建立本机连接、再恢复 5G**。

Unofficial source patches for [SkyPhone](https://github.com/anandx/skydive-ios) and a single-device investigation of [issue #25](https://github.com/anandx/skydive-ios/issues/25).

**[Read the device report](REPORT.md) · [中文进度与真机测试报告](REPORT.zh-CN.md) · [Proxy implementation and tests](patches/01-proxy.patch)**

On our iPhone, TestFlight 113 with Shadowrocket worked on Wi-Fi. Starting a new session on 5G still failed. In a separate Lab 110 test, we established local control with cellular data off, kept the same session alive and restored 5G. Voice and actual phone control then worked. We have yet to reproduce that workaround in the official app.

## Choose the source to review

The patches start from [upstream build 107](https://github.com/anandx/skydive-ios/tree/6470130451b2d5246e930a66ccf7bd1a53e8a254). Build 113 is the official app we tested separately. The first patch is sufficient to evaluate the proxy with the original app architecture.

| Target | Added in this step | Status |
| --- | --- | --- |
| [proxy](patches/01-proxy.patch) | Opt-in Trojan over TCP/TLS for selected HTTPS requests, settings, relay, tests and CI hooks | Proxy tested in Lab. Signed integrated build needs separate validation |
| [110](patches/02-lab110.patch) | Lab variant using an existing local VPN, route diagnostics, manual two-stage startup and routing tests | One successful end-to-end 5G recovery on device |
| [111](patches/03-shortcuts111.patch) | Optional pair of Shortcuts actions with a per-run ticket and explicit opt-in for sharing | Built and installed. Automation outcome unconfirmed |
| [118](patches/04-lab118-from-110.patch) | Automatic VPN path check and conditional pairing retry, based directly on 110 | **No device test yet.** Build and host tests passed |

## Check out a complete branch

For the [requested comparison](https://github.com/anandx/skydive-ios/pull/56#issuecomment-8046614968), choose one of the two full checkouts below. Both already include the proxy and Lab changes. They use an existing local VPN supplied separately by SkyPhone. Keep the original app and its VPN configuration. These branches are separate from the proxy PR.

```sh
git clone --single-branch -b lab/110-manual-5g https://github.com/Wj-119/skydive-ios.git Lab110
git clone --single-branch -b lab/118-cellular-wip https://github.com/Wj-119/skydive-ios.git Lab118
```

From either checkout, follow the build instructions below. For Lab 118, run `python3 Tests/LabDirect/run.py` from its root for local checks. See [the test procedure and limitations](REPORT.md#lab-118-test-procedure) before trying it on a phone.

## Reproduce from source

Use Git and Python 3 from the root of this repository. Choose one target per fresh checkout. The script applies all required steps in order, checks each Git tree ID against the archived revision and leaves the changes staged for review. It does not build, sign or install anything.

```sh
git clone https://github.com/Wj-119/skyphone-lab.git
cd skyphone-lab
git clone --no-checkout https://github.com/anandx/skydive-ios.git upstream
git -C upstream -c core.autocrlf=false checkout --detach 6470130451b2d5246e930a66ccf7bd1a53e8a254
python3 apply.py upstream proxy
cd upstream
git diff --cached --stat
bash Scripts/test-trojan.sh
```

Choose `110`, `111` or `118` in place of `proxy`. Lab 118 uses patches 01, 02 and 04. It skips the 111 Shortcuts patch. The script is only for a fresh upstream checkout. If a check fails, keep the output and use a fresh checkout before retrying.

The shell test runs the C wire tests. On macOS with Xcode 27 it also runs the Swift loopback smoke test and type-checks the iOS integration. For the full build, follow the pinned project's [prerequisites](https://github.com/anandx/skydive-ios/blob/6470130451b2d5246e930a66ccf7bd1a53e8a254/README.md) and run `bash Scripts/build-macos.sh` from the patched checkout. It downloads dependencies, builds without signing and runs Swift tests. Signing, entitlements and on-device pairing remain separate. No IPA or signing materials are distributed here.

## Review guide

- Under `Examples/CellUseDemo`, start with `TrojanRoute.swift`, `TrojanRelay.swift`, `TrojanSettings.swift` and `TrojanWire.c`. See `Tests/Trojan` for the fixtures. The proxy is off by default. It permits only HTTPS on port 443 to `chatgpt.com` and `auth.openai.com` for the selected account and session requests. Browser sign-in, WebRTC media and local device control have separate paths.
- For Lab 110, follow `runCellularStart` in `GlideHome.swift`, `prepareOfflineControl` in `ProbeModel.swift` and `LabCellularPanel.swift`. Lab depends on a separately supplied local tunnel. For 111, see `StartSkydiveIntent.swift`.
- The Chinese proxy notes inside patch 01 describe the original build environment. Use the report here for current test status. The manual sequence briefly interrupts mobile data. Restore it if the experiment stops early. Starting a voice session shares the microphone and entire screen, including visible notifications, with OpenAI.

## License and privacy

[Apache-2.0](LICENSE) with [upstream attribution](NOTICE). Keep the original project's notices and third-party licenses with derived builds. For reports, share build numbers, network state, failure stage and redacted error labels only. Keep pairing files, credentials, device identifiers and private screen content out of public issues.
