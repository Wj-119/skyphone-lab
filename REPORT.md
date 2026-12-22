# Starting phone control on Wi-Fi and 5G

> **Lab 112 status.** We have no successful end-to-end Shortcuts test for Lab 112. Lab 111 introduced the actions. The local 112 draft retains them and adds a separate one-tap experiment without Shortcuts. Neither automation has been verified on device. The successful 5G result used **manual steps in Lab 110**.

22 December 2026 · [中文](REPORT.zh-CN.md) · [Source and tests](README.md) · [Upstream discussion](https://github.com/anandx/skydive-ios/issues/25)

**A new session failed on 5G. An existing local session survived a return to 5G in one Lab 110 trial.** This distinction gives us two separate cases to test. The observations below come from one iPhone.

## Official app

We tested SkyPhone **0.30.0 (113)** from TestFlight with **Shadowrocket 2.2.93 (3488)** after the [maintainer's instructions](https://github.com/anandx/skydive-ios/issues/25#issuecomment-7955273705) for the included route `10.7.0.1/32`.

| Starting condition | Observed result |
| --- | --- |
| Connected to Wi-Fi | Voice and phone control worked |
| Cellular data on, no Wi-Fi network joined | Could not start a usable session on 5G |

Initial pairing had previously succeeded. We had seen the original app stay on **Connecting** in an earlier setup. We have no stage-specific trace for this latest 113 failure or separate controlled reconnect result for 113. The diagnostic strings below came from Lab.

## What we changed and measured

Lab used the original SkyPhone local VPN and a separate app-level proxy. This differs from the Shadowrocket test above. Lab build numbers are independent of TestFlight build numbers.

| Revision | Evidence |
| --- | --- |
| 108 | Voice and phone control worked on Wi-Fi using the original tunnel. Ending the original voice session left Lab usable while the tunnel stayed up. Removing the original app removed that dependency's configuration |
| 109 | Wi-Fi worked. On 5G, testing the fixed port and the Bonjour-advertised port produced the same failure. The two ports matched. With cellular data off, a local check could create a session and capture the screen |
| 110 | Direct startup still failed with data on. Keeping a local session open through the transition allowed voice and phone control after 5G returned |
| 111 | Built and installed. Added two opt-in Shortcuts actions for the same sequence. End-to-end automation remains unverified |
| 112 | Local design experiment only. Investigating selection of the local VPN interface while cellular stays on. No build or device result |

### Reproducing the successful Lab 110 trial

1. Keep the original local tunnel connected and the phone unlocked. Leave Wi-Fi enabled without joining a network. Finish existing voice sessions. Use the experimental cellular startup panel in Lab.
2. Briefly turn **cellular data off** in Control Center. Return to Lab and start the local connection. This step captures the screen locally. Wait for the prompt to restore data.
3. Turn **cellular data on** again and wait for 5G. Within 60 seconds of local connection, check the original session in Lab. The app checks the route, a fresh frame and input readiness before sharing.
4. With permission to share the screen and microphone, start voice on that same connection. In this trial the phone responded to voice and carried out an actual on-screen action.

Restore cellular data even if the test aborts. The procedure needs Lab's session handling. We have no result for this procedure in stock 113 or for 4G. Repeated success after a cold start is still unmeasured.

### Where the investigation stands

Lab reported `remote_pairing_connect_failed` at `pair_verify`. In the [pinned DeviceHub implementation](https://github.com/JaviSoto/device-hub-ios/blob/1fcdfb0a6799b62f05625d0cbb359bec57256b94/Rust/DeviceHubFFI/src/protocol.rs#L230-L250), this error can occur while opening the TCP connection, before credential verification. The label alone does not identify a timeout, refusal or routing decision. The proxy test returned HTTP 200 for both target hosts, which only confirms those HTTPS responses.

The next useful comparison is a fresh local connection versus an already established one with cellular data on. A diagnostic build could record the connection stage, interface class, elapsed time and a redacted socket error category for each case. We want to establish control while cellular stays enabled, without Shortcuts or manual network changes.

## How to evaluate the code

The [proxy patch](patches/01-proxy.patch) can be tested independently of the Lab changes. Its C tests cover fragmented CONNECT requests, authorization, destination restrictions, size bounds and framing. The Swift fixture checks request selection and a simulated TLS failure. A real signed build is still needed to assess the combined upstream configuration. See the [reproduction steps](README.md#reproduce-from-source).
