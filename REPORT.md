# Starting phone control on Wi-Fi and 5G

**[Lab 118 source](https://github.com/Wj-119/skydive-ios/tree/lab/118-cellular-wip) · Work in progress. No on-device test yet.** The unsigned iOS build and automated tests passed. We have no successful fresh connection with cellular data on throughout and no Wi-Fi joined.

**[Lab 110 source](https://github.com/Wj-119/skydive-ios/tree/lab/110-manual-5g) · One successful manual trial.** We established local control with cellular data off, then restored 5G before starting voice. [Compare the two source trees](https://github.com/Wj-119/skydive-ios/compare/6f702c500a66f593a1d51ed07500777612b65745...4f3297474d0d12f7729c5dd40005b957aa4356e2).

> **Lab 112 status.** We have no successful end-to-end Shortcuts test for Lab 112. Lab 111 introduced the actions. The local 112 draft retains them and adds a separate one-tap experiment without Shortcuts. Neither automation has been verified on device. The successful 5G result used **manual steps in Lab 110**.

Updated 25 December 2026 · [中文](REPORT.zh-CN.md) · [Source and tests](README.md) · [Upstream discussion](https://github.com/anandx/skydive-ios/issues/25)

**A new session failed on 5G. An existing local session survived a return to 5G in one Lab 110 trial.** This distinction gives us two separate cases to test. The phone observations come from one iPhone. Lab numbers are independent of TestFlight build numbers.

## Official app

We tested SkyPhone **0.30.0 (113)** from TestFlight with **Shadowrocket 2.2.93 (3488)** after the [maintainer's instructions](https://github.com/anandx/skydive-ios/issues/25#issuecomment-7955273705) for the included route `10.7.0.1/32`.

| Starting condition | Observed result |
| --- | --- |
| Connected to Wi-Fi | Voice and phone control worked |
| Cellular data on, no Wi-Fi network joined | Could not start a usable session on 5G |

Initial pairing had previously succeeded. We had seen the original app stay on **Connecting** in an earlier setup. We have no stage-specific trace for this latest 113 failure or separate controlled reconnect result for 113. The diagnostic strings below came from Lab.

## What we changed and measured

Lab used the original SkyPhone local VPN and a separate app-level proxy. This differs from the Shadowrocket test above.

| Revision | Evidence |
| --- | --- |
| 108 | Voice and phone control worked on Wi-Fi using the original tunnel. Ending the original voice session left Lab usable while the tunnel stayed up. Removing the original app removed that dependency's configuration |
| 109 | Wi-Fi worked. On 5G, testing the fixed port and the Bonjour-advertised port produced the same failure. The two ports matched. With cellular data off, a local check could create a session and capture the screen |
| 110 | Direct startup still failed with data on. Keeping a local session open through the transition allowed voice and phone control after 5G returned |
| 111 | Built and installed. Added two opt-in Shortcuts actions for the same sequence. End-to-end automation remains unverified |
| 112 | Local design experiment only. Investigating selection of the local VPN interface while cellular stays on. No build or device result |
| 114 | Wi-Fi startup worked. In one 5G check the pairing TCP connection was refused before the control tunnel. The manual sequence remained usable |
| 115 | Both Start session and Test phone control crashed. 116 corrected the worker callback handling |
| 116 | Excluding cellular for the pairing socket alone gave “unreachable” with data on. After turning data off for five seconds the screen check passed |
| 117 | With 5G on, both VPN-bound connection methods reported refusal. Manually reconnecting the VPN with data still on did not help |
| 118 | **No device test yet.** The unsigned iOS build and automated tests passed |

### Reproducing the successful Lab 110 trial

1. Keep the original local tunnel connected and the phone unlocked. Leave Wi-Fi enabled without joining a network. Finish existing voice sessions. Use the experimental cellular startup panel in Lab.
2. Briefly turn **cellular data off** in Control Center. Return to Lab and start the local connection. This step captures the screen locally. Wait for the prompt to restore data.
3. Turn **cellular data on** again and wait for 5G. Within 60 seconds of local connection, check the original session in Lab. The app checks the route, a fresh frame and input readiness before sharing.
4. With permission to share the screen and microphone, start voice on that same connection. In this trial the phone responded to voice and carried out an actual on-screen action.

Restore cellular data even if the test aborts. The procedure needs Lab's session handling. We have no result for this procedure in stock 113 or for 4G. Repeated success after a cold start is still unmeasured.

### Where the investigation stands

Lab reported `remote_pairing_connect_failed` at `pair_verify`. In the [pinned DeviceHub implementation](https://github.com/JaviSoto/device-hub-ios/blob/1fcdfb0a6799b62f05625d0cbb359bec57256b94/Rust/DeviceHubFFI/src/protocol.rs#L230-L250), this error can occur while opening the TCP connection, before credential verification. The label alone does not identify a timeout, refusal or routing decision. The proxy test returned HTTP 200 for both target hosts, which only confirms those HTTPS responses.

### Lab 117 device controls

With 5G on, both **Test phone control** and **Start session** failed at pairing TCP setup. The fixed port matched Bonjour. On two further checks, cellular data stayed on throughout. I manually reconnected the VPN before the second check. Both runs ended with a refusal on the Network.framework path and a refusal on the interface-bound TCP fallback. The totals were 990 ms and 983 ms, including the 950 ms waiting window. Neither reached the subsequent control tunnel. We cannot identify the source of the refusal from these observations.

With cellular data off, one check failed at the VPN route check. After a manual VPN reconnect with data still off, pairing TCP connected in 2 ms and the screen check passed. No voice test was performed in that check.

### Lab 118 test procedure

**Proposed test only. Lab 118 has not been tested on an iPhone.** This is the [data-on comparison requested by the maintainer](https://github.com/anandx/skydive-ios/pull/56#issuecomment-8046614968). “Fresh” means a new connection using the saved pairing. Keep the existing pairing record.

1. Connect the original local VPN, end existing control sessions and quit Lab. Keep the phone unlocked, cellular data on throughout and Wi-Fi unjoined. Do not use the manual fallback, Shortcuts or a VPN reconnect. Leave **Use Bonjour port** off.
2. Launch Lab 118 and run **Test phone control** once. Record the pairing TCP result, VPN check if shown, retry, control tunnel and screen result separately. This check closes its session.
3. In a separate cold launch under the same conditions, try **Start session** directly. If comfortable sharing the screen and microphone, ask it to open Calculator. Check for a voice reply and actual execution, then Stop and try a second Start. Record those outcomes separately. Keep credentials, pairing files, logs and private screen content off GitHub.

Both entry points use [restoreForStart](https://github.com/Wj-119/skydive-ios/blob/4f3297474d0d12f7729c5dd40005b957aa4356e2/Examples/CellUseDemo/ProbeModel.swift). For eligible sessions, [Network.framework](https://github.com/Wj-119/skydive-ios/blob/4f3297474d0d12f7729c5dd40005b957aa4356e2/Examples/CellUseDemo/LabPairLink.swift) selects the local VPN interface. The [TCP implementation](https://github.com/Wj-119/skydive-ios/blob/4f3297474d0d12f7729c5dd40005b957aa4356e2/Patches/lab-direct.rs) can fall back to an interface-bound socket. Two refusal results trigger a TCP round trip on an app-owned temporary port bound to that VPN address and interface (up to 300 ms). Only a matched round trip permits one retry of the original endpoint with the source address and interface bound (up to 450 ms). The saved-pairing verification remains in place. The temporary listener carries no user data.

- **VPN 自检 · 往返成功** means the temporary port worked. A refusal on **配对重试** would still leave the pairing endpoint unconfirmed.
- Failure to create the listener or validate the return path is inconclusive. **控制隧道 · 未尝试** means the later control tunnel was never attempted.
- An accepted TCP connection alone does not establish input, a fresh frame or voice. If the first connection succeeds, no diagnostic round trip is expected.

The [host checks](https://github.com/Wj-119/skydive-ios/tree/4f3297474d0d12f7729c5dd40005b957aa4356e2/Tests/LabDirect) include two Rust tests of retry conditions and address matching, eight local TCP simulations, 64 off-main callback calls and eight error mappings. The unsigned device build, proxy checks and Swift suites passed. Host tests cannot exercise the actual iPhone VPN or prove a 5G cold start.

## How to evaluate the code

The [proxy patch](patches/01-proxy.patch) can be tested independently of the Lab changes. Its C tests cover fragmented CONNECT requests, authorization, destination restrictions, size bounds and framing. The Swift fixture checks request selection and a simulated TLS failure. A real signed build is still needed to assess the combined upstream configuration. See the [reproduction steps](README.md#reproduce-from-source).
