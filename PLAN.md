# XUNA — Work Plan

Last updated: **2026-12-01** (Asia/Ho_Chi_Minh).

Read [AGENTS.md](AGENTS.md) for canonical instructions and [PROCESS.md](PROCESS.md) for current context. This file owns the ordered task list and task status. [CHANGELOG.md](CHANGELOG.md) records work actually performed; [M01 validation record](docs/roadmap/milestones/M01-bring-up.md) owns detailed acceptance evidence.

Current priority: **Owner-approved local MVP through M05**. Implementation evidence and physical acceptance in [MVP record](docs/roadmap/milestones/MVP-local.md). M01 PCB revision/P07 remain open. M02–M05 builds/tests do not establish physical validation.

## 1. Retained M01 acceptance tasks

Retain outstanding hardware evidence; M02 is now the active priority.

| ID | Status | Task | Who / dependency | Completion evidence |
| --- | --- | --- | --- | --- |
| P01 | Done — 2026-10-11; normal IDE CLI build PASS | Finish PlatformIO IDE installation; open `firmware/`; verify CLI availability and rebuild in the owner's normal environment | Owner/AI; local environment | `pio --version` and successful build log |
| P02 | In progress — USB/ROM passed; model confirmed; PCB revision pending | Connect USB-C data cable; record board markings/revision and detected serial port | Owner physical action | Board identification and port recorded |
| P03 | Done — 2026-10-11; upload/startup PASS | Upload M01; capture startup Serial output | Owner/AI after explicit post-checkpoint confirmation | Upload succeeds; version, Flash/PSRAM and init logs recorded |
| P04 | Done — 2026-10-11; owner confirmed basic checks | Check branding, geometry/colors, idle animation, both buttons, timeout and held-button behavior | Owner physical observation | M01 checklist results, observed failures if any |
| P05 | Done — 2026-10-11; >10-minute stability and no-Monitor startup PASS | Collect idle/happy diagnostics; run at least 10 minutes; test resets and startup without Monitor | Owner with AI analysis | Runtime measurements and stability notes |
| P06 | Done — 2026-10-11; PSRAM diagnostics corrected, build/upload/runtime PASS | Fix only observed M01 issues, then rebuild and repeat affected checks | AI; failure evidence | Relevant tests/build pass and hardware recheck |
| P07 | Pending | Review all acceptance criteria; mark M01 Validated only when physical evidence supports them | Owner/AI | Completed validation record, unresolved issues explicit |
| P08 | Done — 2026-10-11; see [history](CHANGELOG.md#2026-10-11--commit-current-work) | Prepare/review firmware commit, then parent docs and gitlink commit | When owner requests Git delivery | Child commit exists; parent points to it; no unrelated changes |

Build/upload/monitor from the parent repository in a PlatformIO terminal:

```sh
pio --version
pio run -d firmware -e xuna_t_display_s3
pio device list
pio run -d firmware -e xuna_t_display_s3 -t upload --upload-port /dev/cu.usbmodemYOUR_PORT
pio device monitor -b 115200 --port /dev/cu.usbmodemYOUR_PORT
```

Replace the port with the actual device. Upload replaces current board firmware. If upload fails, hold BOOT, tap RST, release BOOT, upload, then tap RST. Detailed troubleshooting is in the firmware README.

Host tests, from repository root:

```sh
c++ -std=c++11 -Wall -Wextra -Werror -Ifirmware/include firmware/test/test_core.cpp -o /tmp/xuna-m01-core-test
/tmp/xuna-m01-core-test
```

Suggested commit messages (do not commit/push automatically):

- Firmware: `feat: implement XUNA M01 T-Display-S3 hardware bring-up`
- Parent: `docs: record M01 handoff and update firmware submodule`

## 2. Active M02 plan — implementation choices Proposed

Owner requested M02; meaningful protocol/library choices still require review before implementation.

**M02 — Flutter + BLE smallest vertical slice:** phone discovers/connects to the device, requests an animation, and receives device status. Do not add voice, backend or digital-life systems to this slice.

1. Prepare a short protocol proposal: service/characteristic UUIDs, schema version, capabilities, minimal animation command/status payload, request IDs, validation, error behavior, timeouts and reconnect/idempotency rules.
2. Confirm unresolved ownership/synchronization policies before implementing pet-life state. The device-authoritative direction is still Proposed in AGENTS.md. M02 can exchange animation/status without prematurely designing persistent life-state synchronization.
3. Evaluate BLE libraries and target mobile OS against actual compatibility/permissions. The owner confirmed retaining the imported Clean/GetX base on 2026-10-11; implement future mobile work within that structure.
4. Implement the minimal device adapter and Flutter discovery/connect/command/status UI once this milestone is requested and meaningful choices are agreed.
5. Add protocol/parser tests, then validate with the actual phone and board, including disconnect/reconnect and invalid commands.
6. Record M02 evidence and update this handoff. Later M03–M07 retain the existing roadmap; do not begin them speculatively.

## 3. Maintaining this plan

- Use task statuses: Pending, In progress, Blocked, Done, or Conditional. They describe tasks, not the AGENTS.md decision/validation vocabulary.
- Mark a task Done only with a date and a link to evidence. Record the reason/dependency when Blocked.
- Keep stable task IDs so history entries can refer to them.
- Update this file when priorities, dependencies or remaining work change; record meaningful plan changes in CHANGELOG.md.
- Keep completed tasks until the milestone closes. Summarize/archive them with links when a later milestone becomes active.
- Proposed future work remains Proposed until the owner requests it and relevant decisions are resolved.

## M02 task checkpoint

| ID | Status | Evidence / next action |
| --- | --- | --- |
| M02-01 | Done — 2026-10-11 | Git/source/tooling inspection; owner selected iOS simulator; see M02 record |
| M02-02 | Done — 2026-10-11 | Owner approved proposal; simulator-first implementation requested |
| M02-03 | Pending | Dependency resolution/native compatibility experiment after approval |
| M02-04 | In progress | Mobile fake Clean/GetX feature + 4 tests PASS; physical adapters pending |
| M02-05 | In progress | Simulator native build/launch PASS; widget flow PASS; real-phone physical matrix pending |
| M02-06 | In progress | Proposal/handoff recorded; append actual implementation and validation evidence later |

Mobile simulator checkpoint delivered: `24026b2` pushed to `mobile` origin/dev on 2026-10-11. Root gitlink delivery was subsequently authorized with the local MVP publication; see current delivery in PROCESS.md.

## Local MVP task checkpoint — 2026-10-11

| ID | Status | Evidence / next step |
| --- | --- | --- |
| MVP-01 | Done | Owner approved M05 scope, device-owned local state and deterministic text V1 |
| MVP-02 | In progress — implemented; physical tests pending | BLE server/mobile adapter, capabilities/results/session dedup; builds/tests PASS |
| MVP-03 | In progress — implemented; LCD observation pending | Four original sprite reactions; core tests PASS |
| MVP-04 | In progress — implemented; physical reboot/power-loss pending | Two-slot versioned/checksummed NVS snapshots; host fallback tests PASS |
| MVP-05 | In progress — implemented; board behavior test pending | Context-specific preference estimator/feedback, bounded episodes, offline quiet routine |
| MVP-06 | In progress — implemented; physical end-to-end pending | Local text intents, consent, source display, forget; 10 mobile tests PASS |
| MVP-07 | In progress | Board build/upload/startup PASS; LCD/buttons owner-confirmed; real iPhone, stability and persistence matrix next |
| MVP-08 | In progress | Owner requested current commit/push; final physical acceptance still pending |

## Git checkpoint — 2026-10-11

Owner authorized publishing local MVP. Firmware be58099 and mobile3846880 are committed/pushed to origin/dev; parent snapshot records their gitlinks. Git delivery is complete in this snapshot; MVP-08 physical acceptance review remains pending. No backend change. Next: real iPhone BLE/learning/persistence matrix in MVP-local.md.

## Technical plan checkpoint — 2026-10-12

| ID | Status | Evidence / next step |
| --- | --- | --- |
| TIP-01 | Done — 2026-10-12 | Proposed plan [XUNA_IMPLEMENTATION_PLAN.md](docs/architecture/XUNA_IMPLEMENTATION_PLAN.md). Slices M04.0–M07 are defined there and **not started** |
| TIP-02 | Pending owner — remaining decisions | D1/D7/D12/D14/D17 approved; remaining decisions follow their evidence gates (plan §18), not a blanket prerequisite for M04 |
| TIP-03 | Done — 2026-10-12 | Session breakdown [XUNA_SESSION_PLAN.md](docs/roadmap/XUNA_SESSION_PLAN.md): S00–S46, Proposed; recommended next S02 → S00 → S01 |
| TIP-04 | Done — 2026-10-12 | Plan audit [XUNA_PLAN_AUDIT.md](docs/architecture/XUNA_PLAN_AUDIT.md). Plan 0.1.1 and session plan rev. 2: Conversation Layer A/B (D17), decisions after evidence (D2, D10, D11a/D11), D14 Flutter pin, D15 checkpoint S42a. All Proposed |
| TIP-05 | In progress — preparation complete | S02 documentation delivered; S00 PASS on Mac. Next S01 awaits board USB + real phone; ADR-0001 acceptance pending |
| TIP-06 | Done — 2026-10-12 | Owner approved D1, D7 (hatch on the device or via the app), D12, D14 (Flutter 3.32.8 pin) and D17 (Conversation A/B, text-first). Recorded in AGENTS.md §3 and plan §18; plan §12 and S06/S10 amended. Next: S02 (ADR-0001 + index) → S00 → S01 |

## Device-first direction checkpoint — 2026-10-12

| ID | Task status | Evidence / dependency |
|---|---|---|
| TIP-07 | Done — documentation only | [Device voice architecture](docs/architecture/XUNA_DEVICE_VOICE_ARCHITECTURE.md), plan 0.1.2/session rev. 3; owner direction recorded, implementation choices Proposed |
| VOICE-01 | Pending — Proposed | Owner research request; hardware feasibility report, no purchase/wiring |
| VOICE-02 | Conditional — Proposed | VOICE-01 + D18 + authorized real audio hardware |
| VOICE-03 | Conditional — Proposed | VOICE-02 + D19 research scope + D11a for cloud |
| VOICE-04 | Conditional — Proposed | VOICE-03 + final service/scope decisions D19/D20 (D11 if applicable) + S28; facts additionally S42 |
| LRN-01 | Done — 2026-10-15, documentation only | [Competitive learning upgrade plan](docs/architecture/XUNA_LEARNING_COMPETITIVE_UPGRADE.md); plan §9.4 Alt D, §9.9 scenarios, §9.10 tricks, §18 L-D1–L-D5 (all Proposed) |
| LRN-02 | Done — 2026-10-15 | Owner approved L-D1–L-D5 (L-D5: touch + IMU + mic research only). D5 and D15 remain open |
| LRN-05 | In progress — slices 1–5 done; board-trial shortcut built 2026-10-15 | Phase 1 learner v3 (lab/shadow): [record](docs/roadmap/learning/learner-v3-phase1-2026-10-15.md); E10 preliminary choice C, tuned γ 0.90 k 1 m 1 bonus 0.15 (Proposed); learner codec + capped v1 migration + §9.6 explanation + LifeCore shadow v3 + §9.5 commit-first parity done (lab); D5 vocabulary added; [E10 packet](docs/roadmap/learning/E10-review-packet-2026-10-15.md) approved (E10-A/B/C); next production gates S12a/D2, S10, S18 |
| LRN-04 | Architecture/D21/D22 and D23 baseline approved; implementation gated | Hybrid online layer: [Cloud plan](docs/architecture/XUNA_CLOUD_IMPLEMENTATION_PLAN.md), [ADR-0007](docs/decisions/ADR-0007-hybrid-offline-online-learning.md); provider/broker/D24 open; E14/E15 not started |
| CLD-00 | Done (documentation only, 2026-10-16) | Cloud authority, identity, stack, privacy and Phase 0–6 baseline; no backend code |
| CLD-01 | Approved (owner-delegated) — 2026-10-17 | [Threat model](docs/architecture/XUNA_CLOUD_THREAT_MODEL.md): assets, flows F1–F9, STRIDE T1–T14; Proposed ordering key, `BrainId` semantics, unsigned exports = claims. Needs owner confirmation |
| CLD-02 | Draft — 2026-10-17 (not frozen) | [Contract draft](docs/architecture/XUNA_CLOUD_CONTRACT_DRAFT.md): conventions, problem codes, idempotency, draft resources, device proof proposal |
| CLD-10 | Scaffold done — 2026-10-17 | `backend/`: modular monolith, rules in `backend/AGENTS.md`, `scripts/check.sh` PASS (ruff, mypy strict, 38/38 pytest with PostgreSQL), CI workflow written (not yet run on GitHub) |
| CLD-11 | Backend done — 2026-10-17 | OIDC owner auth (vendor open), challenges, ECDSA P-256 TOFU pet binding, Pet/Brain/Device tables, idempotency; 59/59 tests with PostgreSQL. Needs firmware Identity V2 + app flow to bind the real pet |
| ID-V2 | Done on board — 2026-10-17 | [Record](docs/roadmap/cloud/identity-v2-2026-10-17.md): P-256 device key, BLE `7a6e000d` proof, E2E bind with local backend PASS. Mobile bind flow built 2026-10-18 (APP-BIND), not yet run on a phone |
| CLD-12 | Backend done — 2026-10-17 | U0-default consent with append-only history, `RequireConsent` guard, append-only audit trail (DB triggers), owner audit endpoint; 78/78 tests with PostgreSQL |
| CLD-13 | Adapter + first benchmark done — 2026-10-17 (Gemini temporary: `gemini-3.5-flash-lite`); persona "no hearing/seeing" rule re-benchmarked 2026-10-18 (14/14); Bifrost run pending its key | `openai_compatible` streaming adapter, conversation SSE endpoint (U3), Vietnamese benchmark script; internal AI over OpenVPN is the temporary provider. Needs the owner's endpoint URL/model and a VPN run |
| AUTH-FB | Validated end to end — 2026-10-17 (Play Store emulator + local backend) | Project `xuna-pet`; backend verifies Firebase ID tokens; app has Google sign-in, cloud check, sign-out (77/77 tests, APK PASS). Pending: enable Google provider + re-download config, real sign-in on phone/emulator, then the app bind flow (Identity V2 proof → `POST /v1/pets`) |
| VOICE-TTS-OVERLAP | Built — 2026-10-23 (host tests only) | `spoken_turn`: TTS overlaps the text stream (≤ 2 parallel, in-order audio, cancel on close), first piece may end at a comma, `finished.firstAudioMs`. check.sh with PostgreSQL 140 passed (Windows, PostgreSQL 16.15). Next: five phone turns |
| VOICE-WS | Proposed — 2026-10-23 | [WebSocket voice design](docs/roadmap/voice/voice-websocket-design-2026-10-23.md): slices WS-1…WS-4, owner decisions D-WS1…D-WS5 |
| APP-AUTOCONNECT | Built — 2026-10-23 (host tests only) | Reconnect to the last device on app open: `DevicePreferences` in `AppHive` (`device_preferences_v1`, default on), `AutoConnectDeviceUseCase` (find → connect → PetId check), `DeviceRepository.find` with early-stop scan, Device-tab toggle; scan button turns into "KẾT NỐI XUNA" after a scan; chat mic centred and 72 px. 182/182 tests. Next: phone + board run |
| APP-BIND | Built 2026-10-18; owner rebound the real pet from the iPhone 2026-10-23; phone checks reported done 2026-10-23 | Mobile: BLE `7a6e000d` proof codec/transport + capability byte 3 bit 0; cloud client for challenges/pets/consents (Idempotency-Key, `schemaVersion`, problem codes → Vietnamese); `BindPetToCloud`; Device-tab account card bind + U1–U3 consent sheet; chat streams AI replies (SSE) when signed in + bound + U3, local templates otherwise. 119/119 tests. Next: phone validation (PROCESS "Next session plan") |
| CLD-14 | Gated by Cloud gate (c) | Candidate/confirm/device-commit pipeline | Snapshot v2 on the board + durable `PetId` over BLE + local export; then contracts, scaffold, auth/identity, consent, provider benchmark and confirmation pipeline |
| S19b | Done (host) — 2026-10-19 | D/E/stability scenarios on `BoardLab`; boot policy in `xuna_core` `BootSequence` (main.cpp uses it; board upload + boot re-check pending). Egg devices no longer save before hatching (`IdentityGatedCommit`), so they keep booting |
| CLD-20 | Planned after Phase 1 | Encrypted backup, export, restore and deletion |
| CLD-30–31 | Gated by E15 | Cloud consolidation experiment and bounded suggestions |
| CLD-40–41 | Gated by E14 + D19/D22 | Direct-device MQTT/TLS |
| CLD-50/60 | Gated by VOICE decisions / D24 | Voice services and commercial readiness |
| LRN-03 | In progress — slices 1–2 done 2026-10-15 | [Phase 0 record](docs/roadmap/learning/life-lab-phase0-2026-10-15.md): closed-loop learner bench, 95/95 native PASS; slice 2: [needs timeline](docs/roadmap/learning/life-lab-needs-timeline-2026-10-15.md), candidate values await owner decision |
| TRIAL-01 | Superseded — 2026-10-16 | Its production path (learner v3 + life-feel + needs/activity Serial log) shipped with the 2026-10-16 artwork upload; owner smoke PASS. The 1–2 h capture was owner-skipped (not validated). Do not upload `5d872d3` |
| S12a | Done on host — 2026-10-15 (ahead of D2, owner choice) | [S12 record](docs/roadmap/sessions/S12-snapshot-v2-2026-10-15.md); layout frozen in plan §7.5; `xuna/persist/SnapshotCodec.h` |
| S12b | Done on host — 2026-10-15 | v1→v2 migration (E10-C cap), `ISnapshotStore` A/B recovery/commit, every-offset torn-write sweep; native 143/143 PASS |
| S18-prep | Done on host — 2026-10-15 | [S18 preparation record](docs/roadmap/sessions/S18-prep-product-learner-2026-10-15.md): `LifeCore` = v3 3 × 5 × 3 via `ProductLearner` + LifeSnapshot v2; GPIO0 `button_greeting`, curious; snapshot lab/trace on v2; native 152/152 PASS. Production unchanged |
| S10-host/codec | Host + design + pure codecs done — 2026-10-16 | [S10 record](docs/roadmap/sessions/S10-host-trusted-time-2026-10-15.md): `ClockModel`, day-part cells, approved opcode 5/7 and Lifecycle V1; feature-gated C++ parser/cache/codec plus Dart encode/decode models and golden tests. Firmware native 182/182, ESP32 build/purity PASS; mobile analyze clean, 45/45 PASS. CommandHandler, transport/UI and board/phone validation remain pending S09/S13/S18 gates |
| S10-sync | Source/host/build + Android install smoke done — 2026-10-17; not uploaded | [Record](docs/roadmap/sessions/S10-sync-2026-10-17.md): production opcode 5, 16-byte BLE queue, capability bit 4, Serial diagnostics, mobile connect + six-hour sync. Firmware native/ESP32 PASS; Flutter analyze and 60/60 tests PASS. AGP 8.2.2 resolves JDK 21 build; APK install/launch PASS. ESP32 physical acceptance pending. |
| S10-hatch | Done on host — 2026-10-29; board upload pending | Production opcode 7 (`Hatch`), same-boot `bornAt` backfill on `TimeSync`, 3-second `GPIO14` hold hatch in `Egg` (`EggHatchHold`), BLE `Lifecycle V1` (`7a6e0013`, capability byte 2 bit 6 = `0x40`), and mobile Egg hatch banner + `TimeSync`-first confirmation flow + `HomeDeviceInfoSheet` lifecycle/clock/birth rows. Firmware native 382/382 PASS, ESP32 build PASS; mobile analyze clean, 334/334 PASS. |
| CLOUD-SPRINT | Done — gate (c) owner-reported met 2026-10-23 (phone export + hash check; measurements not recorded). A + B + C done; D firmware uploaded and gate (b) met on board 2026-10-17 (GATT handle fix) | [Sprint record](docs/roadmap/cloud/cloud-gate-sprint-2026-10-17.md): A firmware Identity V1 (`7a6e000c`, bit 7) — native/ASan 195/195, ESP32 PASS; B mobile identity + `xuna.export.v1` JSON export — analyze clean, 72/72 PASS. C backend CLD-10/11/12/13 done (CLD-01 approved by delegation, CLD-02 draft); D board upload done 2026-10-17, gate (c) waits for the upgraded app on a phone. All committed and pushed to `origin/dev` |
| D3 | Approved and implemented in core — 2026-10-15 | 120 s feedback window, direct input invalidates; `ProductLearner`/`LifeCore` expiry, native 164/164. BLE result code for `expired` and board-trial firmware pending (S18) |
| S22 | Done — 2026-10-15 (owner decisions) | [S22 packet](docs/roadmap/sessions/S22-decision-packet-2026-10-15.md): D4 UCB labelled in "Why?", D6 off, "mình – bạn", vi-first, follow-up for missing context, phrase table approved, D16 deferred. Next: S39 (pure Dart extractor) |
| S39 | Done — 2026-10-15 (mobile, pure Dart) | [S39 record](docs/roadmap/sessions/S39-layer-a-extractor-2026-10-15.md): Layer A LocalRuleExtractor + `CandidateEvent`; mobile 39/39 PASS, analyze clean. Not wired (S27a); device opcode 6 is S24a |
| S24a | Done on host — 2026-10-15 | [S24a record](docs/roadmap/sessions/S24a-stated-preference-2026-10-15.md): opcode 6 parse (flagged off in production), stated evidence w_s 0.5 / cap 2 [P], explanation `Told`, section 12; native 179/179. ESP32 RAM +648 B (shared learner cells). Wiring S18, app S27a, tuning S25 |
| S13 + S18 | Implemented + initial board smoke PASS — 2026-10-16; remaining board checks owner-skipped, not validated | Production switch to `LifeCore` + LifeSnapshot v2 in NVS `life0/life1` (v1 keys kept as rollback), ERROR_SAFE, commit budget, `IdentityRecord` MigratedFromV1; static scratch (recover ≈ 6 KB stack on Xtensa). Absorbs S08b/S09 |

M04 S00–S21 remain unchanged in implementation scope. M05a/Foundation text or simulation stays independent of voice hardware; M05b keeps memory/privacy/recovery; M05c extends Foundation; M05d vs Evolution order remains D15/S42a. M06/M07 may consume validated voice-originated evidence without treating spoken reports as sensor observations. (Historical 2026-10-12 note; for current next sessions see session plan §9.)

## S02 documentation delivery — 2026-10-12

Owner requested incremental execution. Decision index and Proposed ADR-0001 now exist; S02 documentation done criteria are met. ADR acceptance remains pending, no decision silently approved. Preserved prior uncommitted documentation. Corrected T14 table to match separately gated voice research; no implementation/dependency/hardware changes or commit/push. Next: S00 environment and baseline verification on the current Mac.

## Preparation execution — 2026-10-12

| Session | Status | Evidence / next action |
|---|---|---|
| S02 | Done — documentation deliverables | Decision index + Proposed ADR-0001; acceptance pending |
| S00 | Done — baseline PASS | PROCESS latest S00 record; firmware/host/mobile PASS; Flutter 3.32.8 pinned; lock unchanged |
| S01 | In progress — phone acceptance deferred | ESP32 connected; partition/NVS backup verified with hashes (PROCESS latest record). Phone-dependent transcript/acceptance pending |

No M04 implementation session started; no upload, commit/push or gitlink update. Mobile `.fvmrc` is uncommitted.

## Firmware-first checkpoint — 2026-10-12

| Session | Status | Evidence / next action |
|---|---|---|
| S03 | Done | [v1 characterization record](docs/roadmap/sessions/S03-v1-characterization.md); golden fixtures, host/sanitizer suites and ESP32 build PASS; production unchanged |
| S04 | Done | [Portable core record](docs/roadmap/sessions/S04-portable-core.md); native/sanitizers/build PASS, zero size delta; no upload |
| S01 | In progress — app work deferred | ESP32 backup prepared; owner chose Android for future native/BLE/physical acceptance, not yet validated |

No commit/push or gitlink change; firmware tests/README are uncommitted.

## S04 handoff — 2026-10-12

S04 complete: portable core, Unity suites, native environments and purity guard. Next S05 fixed-point/RNG/ClockModel (pure firmware), with S07 also eligible. Keep Android app work deferred and S01 board-upload gates. Verification evidence: [S04 record](docs/roadmap/sessions/S04-portable-core.md). Changes uncommitted; gitlinks unchanged.

## S05 checkpoint — 2026-10-12

| Session | Status | Evidence / next action |
|---|---|---|
| S05 | Done — pure logic | [Foundation evidence](docs/roadmap/sessions/S05-foundation-primitives.md); native/sanitizer 12/12 PASS; target compile smoke and ESP32 build PASS; no wiring/upload |
| S06 | Pending — pure part eligible | Board/NVS steps still require S01; no work started |
| S07 | Pending — recommended next | S04 prerequisite met; host-only event/registry/queue work while Android acceptance is deferred |

This follows existing dependency order; M04 still precedes M05. No app/hardware work, commit/push or gitlink update.

## S27a checkpoint - 2026-10-16

Mobile simulator wiring is in progress: candidate confirmation, context follow-up, opcode 3/6 encoding and capability gating are implemented. Flutter analyze PASS and 40/40 tests PASS. Device-grounded explanation replies remain pending S26/S27.

## S25/S26 checkpoint - 2026-10-16

Owner approved `w_s=0.5`, cap 2 as S26 starting defaults. Stated-vs-rated and pre-cap sensitivity evidence is recorded under `docs/research/`. The pure 20-byte explanation codec and golden test pass on host; ESP32 build passes unchanged. Production wiring remains gated by S13/S18 because BoardLearner plus snapshot v1 cannot persist stated evidence.

## S07 checkpoint — 2026-10-12

| Session | Status | Evidence / next action |
|---|---|---|
| S07 | Done | [Event foundation record](docs/roadmap/sessions/S07-events.md); native/sanitizer 18/18, Xtensa smoke and ESP32 build PASS |
| S05-fix-01 | Done | [Time epoch fix](docs/roadmap/sessions/S05-fix-01-time-epoch.md); native/sanitizer 19/19 and target compile/build PASS; no deployed state migration |

User preference: explain each session's purpose/scope in clear Vietnamese before starting. No firmware wiring/upload, commit/push or app work in S07.

## S05-fix-01 handoff — 2026-10-12

Compact UTC-minute epoch aligned with event contract; regression and target checks PASS. Next S06 pure identity/hatch/migration, leaving board/NVS acceptance gated on S01. No upload, commit/push or app work.

## S06 partial checkpoint — 2026-10-12

| Session | Status | Evidence / next action |
|---|---|---|
| S06 | In progress — pure core implemented | [Identity core record](docs/roadmap/sessions/S06-identity-core.md); native/sanitizer 23/23 PASS; target smoke/build PASS. Storage/RNG/gesture/wiring/board checks pending S01 |
| S14 | Pending — next eligible firmware session | ActivityFsm pure logic; S07 prerequisite met. Does not bypass S06/S01 integration gates |

No board upload/NVS operation, app work, commit/push or gitlink change.

## S11 preparation checkpoint — 2026-10-12

| Item | Status | Evidence / next step |
|---|---|---|
| S11 harness/restore preparation | Done — builds only | [E4/E5 record](docs/research/E4-E5-storage.md); external isolated projects, no firmware merge |
| S11 runtime E4/E5 | Pending prerequisites | Board USB absent; reconnect, refreshed NVS/full-image backup, S01 or explicit experiment exception; owner power-cut participation |
| ADR-0002 / D2 | Proposed / undecided | Draft created; choose storage only after measurements |

Earlier "S11 can run without Android" means the measurements do not need Android; it does not waive the S01 upload/baseline gate. S11 is not Done. No upload, format, commit/push or gitlink change.

## Static UI priority — 2026-10-12

| Item | Status | Evidence / next action |
|---|---|---|
| UI-static-01 reference scene | Done — build/upload/owner visual PASS | [Static scene record](docs/roadmap/ui/UI-static-scene.md); RGB565 Flash, one-time draw, 23/23 host regression, fresh NVS preserved |
| S11 runtime | Deferred — owner explicitly paused | Prepared harness retained; do not resume or upload benchmark without owner request/gates |
| S01 Android acceptance | Pending | Static LCD acceptance does not validate BLE/learning/persistence matrix |

Firmware UI upload specifically authorized by current user request; existing milestone/storage decisions remain unchanged. No commit/push or gitlink update. Exact PCB revision and long-run/thermal validation remain open.

## Animated UI / publication checkpoint — 2026-10-12

| Item | Status | Evidence |
|---|---|---|
| UI-animation-02 | Implemented; owner provisionally accepted | [Animated scene record](docs/roadmap/ui/UI-animated-scene.md); final build/upload PASS, native/sanitizers 25/25, corrected seam/dark toes |
| Today's Git delivery | Done in parent commit containing this entry | Firmware c84d4e3; mobile 77d27ec; parent docs and child gitlinks; no push |
| S11 | Paused at owner's request | Source archive preserved; runtime/D2 not performed/approved |
| S01 / full S06 | Pending | Android/BLE baseline and identity storage/wiring checks remain open |

No automatic next feature session or S11 resume. Wait for owner's next UI/session request. PCB revision, long-run/thermal and full BLE regression remain unvalidated.

## Mobile rules and refactor checkpoint — 2026-10-13

| Item | Status | Evidence |
|---|---|---|
| MOB-RULES | Done — owner-requested | `mobile/AGENTS.md` (Clean Architecture rules, base widget rule), `mobile/docs/FEATURE_TEMPLATE.md`, `mobile/CLAUDE.md` |
| MOB-TOOLCHAIN | Done on this Windows machine | Flutter 3.32.8 installed via fvm; VS Code workspace points to it; `pubspec.lock` restored and unchanged after `fvm flutter pub get` |
| MOB-REFACTOR-01 | Implemented; host tests PASS | `features/device`, `conversation`, `home` migrated to the rules without protocol change; analyze clean, 16/16 tests on 3.32.8. Native build, real phone and board not run |
| S20 golden vectors | Done — 2026-10-19 | `firmware/sim/golden.cpp` → `mobile/test/fixtures/firmware/learning_v1.json`; Dart learner removed from the simulator (G17 resolved); app now accepts curious in life/memory values |
| REACT-LEARN | Done (host) — 2026-10-19 | D6 revised: device pet/shoo reactions teach (w 0.3, 10 s window), app ratings removed, greeting learning + spontaneous idle choices on. Board trial pending |
| ROUTINE-LEARN | Done (firmware, host) — 2026-10-20 | `HabitPredictor` (48 hour slots + mean minute, prequential gate), anticipation via curious before the usual arrival, snapshot section 7. Life Lab: routine owner 4–6/7 days on time, 0 false alarms; random owner never. App display and board trial pending |

Mobile changes are uncommitted; gitlink unchanged. Physical BLE/learning acceptance (S01, MVP-08) remains open and is not affected by host tests.

## S01 Android acceptance — 2026-10-13 (in progress)

Android 15 phone and ESP32 connected; fresh NVS backup/hash and idle serial smoke PASS. Owner approved S01-fix-01 for missing Android BLE permissions; manifest updated. Flutter 3.32.8 analyze clean, 16/16 tests PASS. Native debug APK build PASS; install blocked by phone (INSTALL_FAILED_USER_RESTRICTED), awaiting owner USB-install setting/prompt. Physical BLE/learning/persistence acceptance pending. Evidence and external backup paths: PROCESS latest S01 entry. Permission/docs edits uncommitted; no firmware upload/erase, commit/push; S11 stays paused. Actual existing mobile HEAD is cebaf1c (earlier uncommitted handoff superseded).

## S01 Android BLE smoke — 2026-10-13

APK install/launch, runtime Nearby devices permission, physical scan/connect/GATT reads PASS. Four animation requests reflected in status; owner confirms LCD/buttons. Quiet Idle → reject → learned Happy; feedback 1, memory 1/8 with button provenance. USB-UART reboot/reconnect retained preference/memory and expired pending suggestion. Detailed evidence: PROCESS latest S01 entry and MVP-local.md. Physical power cuts, forget/text/error matrix and raw-byte transcript remain pending; S01 In progress. No firmware change/upload, commit/push; S11 paused.

S01 continuation: one owner-operated power cut retained learned preference/memory. Active-time rollback recorded and attributed to existing five-minute checkpoint contract. Forget plus USB-UART reboot/reconnect PASS (memory/feedback 0, preferences Idle, lifetime preserved). Text confirmation, raw bytes/error matrix and full cut matrix pending; S01 remains In progress. Evidence: PROCESS / MVP-local latest entries.

S01 text follow-up: owner confirmed like; device reads feedback/memory 1 with text-confirmed provenance. Pre-confirmation counter not observed, still pending. Requested nRF Connect installation for required raw-byte transcript; S01 remains In progress. One test-created text episode remains on device. No firmware change, commit/push.

## S01 observed read baseline — 2026-10-13

nRF Connect installed and connected. Five physical characteristic reads captured as raw hex: capabilities 8 B, status 16 B, life and both memory pages 20 B each. Life feedback 1/memory 1/pending 0; confirmed-text episode observed. Evidence: [S01 observed transcript](docs/roadmap/sessions/S01-v1-observed-transcript.md) (root-relative path); raw XMLs outside Git. No writes/upload in this read step. Scripted writes/error matrix and power-cut matrix remain pending; S01 In progress, S11 paused. Docs uncommitted; no commit/push.

S01 raw command follow-up: Notify enabled; observed 7-byte Suggest Quiet attempt returned invalid_length (2), request 1; no pending suggestion or memory/feedback changes. Recorded actual transmitted bytes/status/life in S01-v1-observed-transcript.md. Valid 8-byte command with fresh request 2 pending. No firmware/code changes, commit/push.

S01 raw Suggest Quiet request 2: actual 8-byte write accepted (OK), choice Idle, pending ID 2/canFeedback 1. Feedback/memory remain 1; both memory pages unchanged. Raw hex and capture copies recorded in S01-v1-observed-transcript.md. Approval request 3 targeting 2 remains next; no firmware upload, code change, commit/push.

## S01 automated inspector cases — 2026-10-13

Owner requested direct operation. ADB drove nRF Connect Byte Array writes after verifying entered hex. Approval request 3/target 2 PASS: feedback/memory 1→2, episode source 1. Exact duplicate request 3 PASS: OK, counters remain 2. Reused ID 3 with rejection payload PASS: conflict 6, no learning. New feedback request 4 without active pending PASS: invalid_argument 4, no learning. Raw status/life/both memory pages for each case in S01-v1-observed-transcript.md and external case JSON/XML captures. Pending suggestion 5 created (OK/canFeedback 1); awaiting owner GPIO0 press before feedback invalidation test. No firmware upload, source change, commit/push; S01 In progress, S11 paused.

## S01 raw inspector script complete — 2026-10-13

Pending request 5 accepted. Owner pressed GPIO0; feedback request 6 targeting 5 rejected (invalid_argument 4), pending cleared and counters unchanged at 2. Forget request 7 OK; memory/feedback 0, both preferences Idle, active lifetime 5991 retained. Full required inspector script now captured as actual writes + status/life/both memory pages in S01-v1-observed-transcript.md. These satisfy the observed transcript portion, not full S01. Remaining: ten-cut matrix, feedback/connected diagnostics, pre-confirmation text observation, off/deny/timeout and standalone/routine checks. Device now cleared of test episodes. No firmware upload/source change, commit/push; S11 paused.

Owner deferred remaining S01 physical matrix to a later session. Stop current device actions; next resume: fresh device/backup verification, controlled five-idle/five-post-feedback cut checks, BLE/feedback diagnostics and text pre-confirmation evidence. Required raw inspector sequence complete; S01 remains In progress, not Validated. Device has feedback 0/memory 0, preferences Idle after Forget; nRF connection may remain open. No commit/push requested.

## S01 commit checkpoint — 2026-10-13

Owner requested committing current changes. Mobile f756225 commits Android Bluetooth permissions; the parent commit containing this entry records its gitlink plus S01 validation/handoff and observed transcript. Firmware c84d4e3 and backend unchanged. Prior uncommitted descriptions are historical; no push. S01 remains In progress with remaining physical checks deferred by owner; S11 stays paused. Existing Flutter analyze/16 tests, native APK build/install and physical smoke/inspector evidence retained; commit checks: whitespace PASS. No new device operations or tests during commit-only delivery.

## M04 offline implementation checkpoint — 2026-10-14

| Session | Status | Evidence / next action |
|---|---|---|
| S14 | In progress — implementation added; validation pending | [ActivityFsm record](docs/roadmap/sessions/S14-activity-fsm.md); native/sanitizer/ESP32 checks require the pinned toolchain |
| S15 | In progress — implementation added; validation pending | [Needs/Mood record](docs/roadmap/sessions/S15-needs-mood.md); native/sanitizer/ESP32 checks require the pinned toolchain |
| S16 | In progress — implementation added; validation pending | [Action policy record](docs/roadmap/sessions/S16-action-policy.md); native/sanitizer/ESP32 checks require the pinned toolchain |
| S17 | In progress — implementation added; validation pending | [FSM/visual wiring record](docs/roadmap/sessions/S17-fsm-visual-wiring.md); native/sanitizer/ESP32 checks require the pinned toolchain |

No board upload/NVS operation, app work, commit/push or gitlink change in these offline sessions.

## Learning Engine upgrade checkpoint — 2026-10-14

| Layer | Status | Evidence / gate |
|---|---|---|
| L1 bounded contextual preference | Implemented in isolation; validation pending | `firmware/lib/xuna_core/include/xuna/learning/PreferenceLearnerV2.h`, `firmware/test/test_learning_engine/test_main.cpp` |
| L2 persistence v2 + v1 migration | Pending | Required before production wiring; preserve BLE payload and reboot semantics |
| L3 feature context/action model | Proposed | Tune with Life Lab evidence; keep bounded and explainable |
| L4 delayed credit/conversation provenance | Proposed | Candidate/confirmation/correction contract required |
| L5 tiny RL/sequence experiment | Future experiment | Only if baseline/holdout data shows L1 is insufficient |

L1 is not yet called validated learning: the local session lacks the pinned PlatformIO/C++ toolchain, and V2 is deliberately not connected to `LifeEngine` or production BLE. No board/mobile/backend operation, commit or push.

## Learning Engine L1.5 checkpoint — 2026-10-14

| Layer | Status | Evidence / gate |
|---|---|---|
| L1 bounded contextual preference | Implemented in isolation; validation pending | V2 learner + deterministic replay tests |
| L1.5 prequential evaluation | Implemented in isolation; validation pending | `PrequentialEvaluator.h` and extended learner tests; integrate with Life Lab later |
| L2 persistence v2 + v1 migration | Blocked by S12a/D2 sequencing | Do not freeze a competing snapshot layout before the approved sectioned codec |

The evaluator is a measurement primitive, not a production learning claim. Snapshot/production wiring remains deferred until the existing M04 storage sequence is authorized and validated.

## Learning Engine L1.6 checkpoint — 2026-10-14

| Layer | Status | Evidence / gate |
|---|---|---|
| L1.6 v1/v2 shadow comparison | Implemented in isolation; validation pending | `LearningShadow.h` + deterministic synchronization tests |
| Life Lab integration | Pending | Requires S18/S19a trace runner and native toolchain |
| Production learner switch | Deferred | Requires shadow evidence, persistence sequence and owner acceptance |

The shadow harness is intentionally not linked from `main.cpp`, `BleManager` or `LifeStorage`.

## Learning Engine L1.7 checkpoint — 2026-10-14

| Layer | Status | Evidence / gate |
|---|---|---|
| Bounded Choose/Feedback trace runner | Implemented in isolation; validation pending | `LearningTrace.h` + replay tests |
| Full S19a Life Lab CLI/DSL | Done — 2026-10-19 (`lifecore_lab`: day/expect, snapshot SHA-256, explanation dump; native/ASan 204/204) | Was: requires S18/S19a sequencing and native toolchain |
| Production event integration | Deferred | Keep `main.cpp`/BLE/persistence unchanged until LifeCore and storage gates |

The current runner is intentionally smaller than the roadmap DSL: it proves learner replay mechanics without pretending M04 LifeCore is complete.

## Learning Engine L1.8 checkpoint — 2026-10-14

| Layer | Status | Evidence / gate |
|---|---|---|
| Numeric explanation contract | Implemented in isolation; validation pending | `LearningExplanation.h` + learner tests |
| Journal/mobile rendering | Deferred | Requires approved mobile contract and production persistence/evidence IDs |
| Causal prose generation | Deferred | Must be derived from numeric evidence; no free-form fabrication |
## Commit checkpoint — 2026-10-14

Firmware gitlink target: a518ede (`feat(firmware): add bounded digital life and learning layers`). Parent commit includes the handoff/roadmap records. No push.

Next actions remain validation-first: native + ASan/UBSan + ESP32 builds, then Life Lab trace integration; persistence v2 and production learner switch remain gated by S12a/D2, shadow evidence and owner acceptance.
## Learning Engine L1.9 checkpoint — 2026-10-14

| Layer | Status | Evidence / gate |
|---|---|---|
| Trace DSL parser | Implemented in isolation; validation pending | `LearningTraceDsl.h` + parser/error tests |
| Learning-focused host runner | Implemented in isolation; validation pending | `firmware/sim/lifelab.cpp`, CSV contract in `firmware/sim/README.md` |
| Full S19a Life Lab | Done — 2026-10-19 | Was: requires S18 `LifeCore::step`, store/clock adapters and native toolchain |

This slice intentionally completes only the learner portion that can be developed without mobile or board access. It does not bypass S10/S13/S18 gates.

## L1.9 commit checkpoint — 2026-10-14

Firmware child commit `f784626` contains the trace DSL, host runner and parser tests. The parent handoff commit records the updated gitlink; no push.

## M04 LifeCore composition checkpoint — 2026-10-14

| Slice | Status | Evidence / gate |
|---|---|---|
| LifeCore event step | Implemented as host/core preparation; validation pending | `firmware/lib/xuna_core/include/xuna/life/LifeCore.h`, `docs/roadmap/lifecore/lifecore-step.md` |
| Session FIFO + clock projections | Implemented as host/core preparation; validation pending | `LifeCoreSession.h`, `docs/roadmap/lifecore/lifecore-session.md` |
| Trace CLI | Implemented for choose/feedback/button/cmd subset; future verbs explicit unsupported | `LifeCoreTrace.h`, `firmware/sim/lifecore_lab.cpp` |
| Snapshot/power-cut lab | Implemented as in-memory experiment; not a storage-layout decision | `LifeCoreSnapshotLab.h`, `docs/roadmap/lifecore/lifecore-snapshot-lab.md` |
| Production wiring / persistence v2 | Deferred | Requires native/toolchain evidence and approved S12a/S13/S19a sequencing |

No mobile, board, BLE transport or backend work was included. No commit/push was made in this slice.
## M04 trace persistence experiment — 2026-10-14

- Fact: `LifeCoreTraceRunner` now drives `LifeCoreSnapshotLab`; `reboot` recovers the newest valid slot, `powercut` fails the next requested commit, and feedback persistence requests are auto-committed in the host experiment.
- Fact: CSV output and Unity coverage now include persist failures, reboot count, final event count and generation. `sync/day/expect` remain explicit unsupported verbs.
- Validation limit unchanged: whitespace and include-resolution checks pass; no C++/PlatformIO toolchain, simulator execution or board/mobile operation was available. No production persistence decision was made.

## M04 review fixes checkpoint — 2026-10-14

| Item | Status | Evidence / next action |
|---|---|---|
| S14–S16 native validation | Done criteria met (native tests green); ASan/UBSan and ESP32 build PASS | [Review fixes record](docs/roadmap/milestones/M04-review-fixes-2026-10-14.md) |
| S17 FSM/visual wiring | In progress — host/ESP32 validation PASS; owner board check pending | Exercise sleep/wake, rejected request (result 5), rest/recovery on the board |
| Energy recovery while Resting/Sleeping | Implemented; values Proposed | Tune `energyRecoveryPerMinute`, decay and dwell values in Life Lab |
| BLE opcode 2 context / Reacting timer restart | Implemented; host-covered via shared `ActionGate`/LifeCore tests | Physical BLE acceptance with S17 owner check |

No board upload, mobile/backend work, commit or push in this checkpoint.

## Mobile UI design system checkpoint — 2026-10-14

| Item | Status | Evidence / next action |
|---|---|---|
| XUNA tokens, fonts, base widgets | Implemented; host tests pass | [Mobile UI record](docs/roadmap/ui/mobile-ui-design-system.md) |
| Four-tab home on real data | Implemented; simulator-transport tests pass | Owner visual check on a real phone with the board |
| Original images (`room`, `avatar`, `book`, `lv1–3`) | Pending | Export from Claude Design into `mobile/assets/images/` and swap stand-ins |
| Base dialogs/snack bars restyle | Implemented; host tests pass (2026-10-29) | `AppDialog` + `AppSnackBar` in `shared/widgets/`, `AppNavigatorImpl` + `GetPageMixin` + `UtilWidget` + `AppColors` aligned to XUNA tokens |
| Routine / Habit anticipation UI (`7a6e0014`) | Implemented; host tests pass (2026-10-29) | Firmware `RoutineCodec` + BLE `7a6e0014`; mobile `PetRoutine` + `HomeRoutineCard` on Home & Journal tabs |
| Locked "SẮP CÓ" features | Deferred | Each needs its own approved session (M06, protocol, VOICE gates) |

## Commit checkpoint — 2026-10-14 (review fixes + mobile UI)

Owner requested committing. Firmware `aa2dbca` (review fixes) and mobile `df7d2ee` (XUNA design system, four-tab home, heading fixes); the parent commit records both gitlinks and the handoff/design docs. No push.

## S18 readiness checkpoint — 2026-10-14

| Item | Status | Evidence / next action |
|---|---|---|
| S18 composition | Partial host preparation; full session not complete | [Source audit](docs/roadmap/sessions/S18-readiness-review.md); dispatch, identity, queue and typed persistence integration missing |
| S10 / S13 prerequisites | Not complete end-to-end | Trusted time/hatch and approved storage v2/migration/wiring required |
| S17 prerequisite | In progress | Existing host/target checks PASS; owner board acceptance remains |
| Offline next step | Available preparation | Execute existing host trace/snapshot experiments; do not claim full S19a |

## S17 board checkpoint — 2026-10-14

- Backup verified by size/hash and device/target NVS partition match; firmware aa2dbca build/upload and Serial boot smoke PASS. Evidence and external backup path in PROCESS.md, S17 board upload smoke.
- Full S17 remains In progress: owner visual/button observations, BLE sleep/wake/rejection, rest/recovery and render timing acceptance pending. Device state preservation not yet checked through BLE.

- S17 owner visual confirmation (2026-10-14): owner confirmed normal XUNA/Idle LCD, GPIO0 Happy and return to Idle, followed by GPIO14 Idle on firmware aa2dbca. Combined with captured button Serial logs, LCD/button smoke PASS. Full S17 remains In progress: BLE sleep/wake/result 5, rest/recovery and render timing acceptance still pending.

## Pet artwork replacement — 2026-10-16

Implemented and uploaded: 16-frame XUNA sprite sheet, four visual states. Native 182/182 and ESP32 build PASS; physical visual acceptance pending. See latest PROCESS.md record.

## Anchored motion revision — 2026-10-16

Implemented 32 timed samples per emotion, fixed feet, no rotation/slide, bounded breath and face motion. Visual tests and ESP32 build PASS. Physical animation acceptance remains pending; see latest PROCESS.md entry.

- 2026-10-16: mobile debug APK built/installed/launched on Redmi for four-expression board checks; owner visual/BLE acceptance pending. No mobile code changes.

## Mobile pet animation — 2026-10-16

Implemented, tested (47/47), Android build/install/launch PASS: shared firmware pet artwork with four state-driven loops in Home and board preview. Physical visual/BLE acceptance pending; no commit/push.

## Shared mobile pet base — 2026-10-16

Implemented AppXunaPet in shared; chat/avatar/journal/growth placeholders updated, room/board use the same base. Analyze clean, tests 48/48, APK build/install/launch PASS. Owner visual review pending.

## Simple mobile backgrounds — 2026-10-16

Implemented three flat pixel backgrounds for Home/Chat/Journal via shared base. Analyze/build and 49 tests PASS; installed/launched on Redmi. Owner visual acceptance pending.

## Owner checkpoint — 2026-10-16

Current display/four emotions/two buttons/mobile BLE smoke: owner-confirmed PASS. Extended 1–2 h trial and power-cut matrix: owner-skipped for this iteration, not validated. Continue local S10 integration and existing foundation gates; cloud Phase 0 plan complete, implementation gated by M05b/S38.

## Gate simplification — 2026-10-16

| Item | Status | Evidence / next action |
|---|---|---|
| S01 | Closed — Accepted with owner-skipped items | Ten-cut matrix, diagnostics windows, text pre-confirmation and off/deny/timeout not validated |
| D2a | Approved | Snapshot v2 in NVS A/B; [ADR-0002](docs/decisions/ADR-0002-storage-layout.md); LittleFS → S32; S11 runtime deferred |
| S08b / S09 | Folded into S13 + S18 | S08a is the byte-compatibility regression |
| S10 | Split | S10-sync after S13 + S18; S10-hatch deferred |
| S17 | Closed on owner smoke | Render ±20% not measured |
| S23 / S24 | Superseded | E10 learner v3, UCB and D3 in `ProductLearner` |
| Cloud gate | Approved revision of ADR-0009 | No backend code until snapshot v2 on board + `PetId` over BLE + local export |

| S08a + integration prep | Done on host — 2026-10-16 | [Record](docs/roadmap/sessions/S13-S18-integration-prep-2026-10-16.md): `V1LifeCoreAdapter`, S01 replay, `NvsSnapshotStore`, real-backup migration check; native/ASan 189/189 |

Current: item 2 uploaded with initial smoke PASS, remaining board checks owner-skipped; item 3 S26/S27-lite source/build complete, not uploaded (see newest section below). [Switch record](docs/roadmap/sessions/S13-S18-switch-2026-10-16.md): native/ASan 190/190, ESP32/purity PASS; verified backup; actual pet Happy/Idle (4 feedback) preserved on host. Board still uses the previous firmware.


## S26/S27-lite source upgrade — 2026-10-16

- **Implemented on host, not uploaded:** opcode 6 + bit 5, explanation READ `000b`, expired result 8; minimal Chat Why and evidence-grounded confirmation reply. [Record](docs/roadmap/sessions/S26-S27-lite-2026-10-16.md).
- Firmware full native/ASan 192/192 each plus final adapter 11/11 each; ESP32/purity PASS. Mobile analyze clean, 59/59 tests, APK PASS, pinned SDK/lock unchanged.
- Board still runs S13/S18. Remaining S13/S18 board checks owner-skipped, not prerequisites for this requested code slice, and not validated. S28-lite physical acceptance deferred. Next recommended code work: S10-sync, when requested. No new board/phone operations or commit/push.


## Git delivery checkpoint — 2026-10-16

Owner requested all pending work committed: firmware `b0f4ded`, mobile `4976147`, then root docs and updated gitlinks. No push requested/performed. Implementation/board validation status remains unchanged; S26 is source/build only, while the board runs the preceding S13/S18 image.

## M06 Knowledge Domains & Knowledge Expert checkpoint — 2026-10-29

| ID | Status | Evidence / next step |
| --- | --- | --- |
| KD-0..KD-5 | Done on host — 2026-10-27..28 | Firmware `KnowledgeProfile` + BLE opcode 10 + projection `7a6e000f` (376/376 native PASS), backend `knowledge` module, mobile UI & orchestration; see [knowledge-domains-plan-2026-10-27.md](docs/roadmap/knowledge/knowledge-domains-plan-2026-10-27.md) |
| KX-1..KX-5 | Done on host — 2026-10-29 | Dual-output `<say>` + Markdown `detail`, mode/domain router, Domain Packs + Working Brief (migration `0011`), Working Conventions + Solved Cases, Owner Reference Documents with U4 consent (ADR-0011, migration `0012`), `HomeController` 5-service refactor; see [knowledge-expert-plan-2026-10-29.md](docs/roadmap/knowledge/knowledge-expert-plan-2026-10-29.md) |
| KX-6 | Done on host — 2026-10-29; physical board + phone + live AI provider trial pending | [KX-6-acceptance-2026-10-29.md](docs/roadmap/knowledge/KX-6-acceptance-2026-10-29.md): 6/6 KX-6 criteria verified on host (`backend` 402/402 pytest PASS, `mobile` 329/329 flutter test PASS, `flutter analyze` 0 issues) |
| PWR-1..2 | Done on host — 2026-10-29; physical board thermal & screen-sleep check pending | [power-thermal-upgrade-plan-2026-10-28.md](docs/roadmap/power/power-thermal-upgrade-plan-2026-10-28.md): Phase 1 (AW9364 init/pulse lock, BLE 0 dBm, 5 FPS quiet pacing) & Phase 2 (3-stage screen sleep `Active`/`Dim`/`Off`, BLE opcode 11 `DisplaySettings`, NVS `xuna_ui`, mobile brightness & screen-wake controls; `firmware` 380/380 native PASS, `mobile` 332/332 test PASS) |

## Universal Device Control checkpoint — 2026-10-30

| ID | Status | Evidence / next step |
| --- | --- | --- |
| UDC-0 | Done — 2026-10-30 | [ADR-0012](docs/decisions/ADR-0012-host-actions.md), [ADR-0013](docs/decisions/ADR-0013-host-identity-and-sessions.md), [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md), threat model T20–T35, consent U5/U6 |
| UDC-1 | S1.1 + S1.2 Done on host — 2026-10-30; S1.3 board acceptance pending | [UDC-1-hid-poc.md](docs/roadmap/device-control/UDC-1-hid-poc.md), [UDC-1-runbook.md](docs/roadmap/device-control/UDC-1-runbook.md); firmware 400/400 native PASS |
| UDC-2 | S2.1 + S2.2 + S2.3 Done on host — 2026-10-30; S2.4 board + phones acceptance pending | [UDC-2-results-2026-10-30.md](docs/roadmap/device-control/UDC-2-results-2026-10-30.md); firmware 411/411 native PASS, mobile 341/341 PASS |
| UDC-3 | S3.1–S3.7 Done on host — 2026-10-30; native `.exe`/`.app` LAN acceptance pending | [UDC-3-results-2026-10-30.md](docs/roadmap/device-control/UDC-3-results-2026-10-30.md): `desktop/packages/xuna_xtp` 17/17 PASS, `desktop/` 14/14 PASS, `backend/` 446/446 pytest PASS (migrations `0013`/`0014`), `mobile/` 356/356 PASS |
| UDC-4 | S4.1–S4.6 Done on host — 2026-10-30; live LLM + LAN acceptance pending | [UDC-4-results-2026-10-30.md](docs/roadmap/device-control/UDC-4-results-2026-10-30.md): `backend/` 452/452 pytest PASS (migration `0015`, 120-item `tool_benchmark_vi.jsonl`), `mobile/` 364/364 PASS |
| UDC-5 | S5.1–S5.5 Done on host — 2026-10-30; physical Android acceptance pending | [UDC-5-results-2026-10-30.md](docs/roadmap/device-control/UDC-5-results-2026-10-30.md), [UDC-5-play-declarations.md](docs/roadmap/device-control/UDC-5-play-declarations.md): `backend/` 457/457 pytest PASS (`POST /v1/hosts/self*`, `local_action_request`, Mode B `android` WS), `mobile/` 377/377 PASS (`xuna/android_host`, `XunaMediaListener`, `XunaHostForegroundService`, prominent disclosures, `play`/`dev` product flavours + `XunaAccessibilityService`) |
| UDC-6 | S6.1–S6.3 Done on host — 2026-10-30; physical iPhone + board acceptance pending | [UDC-6-results-2026-10-30.md](docs/roadmap/device-control/UDC-6-results-2026-10-30.md): `firmware/` 417/417 native PASS (`xuna_ams`), `backend/` 458/458 pytest PASS, `mobile/` 388/388 PASS |
| UDC-7 | S7.1–S7.5 Done on host — 2026-10-31; physical multi-host LAN + board acceptance pending | [UDC-7-results-2026-10-31.md](docs/roadmap/device-control/UDC-7-results-2026-10-31.md): `firmware/` 417/417 native PASS, `backend/` 462/462 pytest PASS (migration `0016`, 50-item multi-host benchmark), `desktop/packages/xuna_xtp` 19/19 PASS, `desktop/` 15/15 PASS, `mobile/` 392/392 PASS |
| UDC-8 | S8.1–S8.6 Done on host — 2026-10-31; native VM + live vision provider acceptance pending | [UDC-8-results-2026-10-31.md](docs/roadmap/device-control/UDC-8-results-2026-10-31.md): Cua Driver `0.38.0` (MIT, Capability Manifest v3), consent `U5`/`U6` (migration `0017`), `desktop/packages/xuna_xtp` 20/20 PASS, `desktop/` 20/20 PASS, `backend/` 469/469 pytest PASS (`10/10` Windows/macOS scripted tasks, `8/8` prompt-injection blocked), `mobile/` 395/395 PASS |
| UDC-9 | S9.1–S9.3 Done on host — 2026-10-31; physical multi-host LAN + board button acceptance pending | [UDC-9-results-2026-10-31.md](docs/roadmap/device-control/UDC-9-results-2026-10-31.md): `browser.current_url` (`R2`, zero URL logging) + `link_to_phone`, `continue_media` + `pause_everywhere`, Remote `Workflows` layout (`opcode 13 arg=4`, `status kind=3 arg=2|3`), `workflow-trigger` & `workflow-slots` (`UDC-T15` R3 rejection); `firmware/` 419/419 native PASS + `xuna_t_display_s3` build SUCCESS, `desktop/packages/xuna_xtp` 20/20 PASS, `desktop/` 21/21 PASS (`10/10` simulated Edge/Chrome/Safari cases), `backend/` 472/472 pytest PASS, `mobile/` 397/397 PASS |
| UDC-10 | S10.1–S10.3 Done on host — 2026-10-31; live multi-week phone/board routine trial pending | [UDC-10-results-2026-10-31.md](docs/roadmap/device-control/UDC-10-results-2026-10-31.md): `host_default {family, hostAlias}` convention kind (3-pick rule `"Gợi ý theo quy tắc"` + chat confirmation, `TargetResolver` tie-breaker, immediate deletion effect, never skips R2+ approval), phone-local content-free `R1` action history + Routine V1 (`7a6e0014`) offer rule (`"Gợi ý theo thói quen"`, `autoExecute = false`, 14-day pause after 2 declines), bond-level daily cap (`0/1/2/3`, policy invariance proven by test), personality wording table; `backend/` 476/476 pytest PASS, `mobile/` 401/401 PASS |
| UDC-11 | S11.1–S11.3 Done on host — 2026-10-31; live LAN wake & desktop coding-agent trial pending | [UDC-11-results-2026-10-31.md](docs/roadmap/device-control/UDC-11-results-2026-10-31.md): Smart Host Wake (`Wake-on-LAN` Magic Packet + `display.wake` + 20 s XTP reconnect wait), Zero-Config App/Project Discovery (`AutoAppScanner` + `AutoWorkspaceIndexer`, `workspace.open` `R2`, `workspace.git_summary` `R1`), and `workspace.coding_agent` (`R2`) + `resume_work` / `wrap_up_work` workflows; `desktop/packages/xuna_xtp` 20/20 PASS, `desktop/` 22/22 PASS, `backend/` 480/480 pytest PASS, `mobile/` actions tests 20/20 PASS |
| UDC-12 | S12.1–S12.5 Done on host — 2026-10-31; live hardware/LAN trial pending | [UDC-12-results-2026-10-31.md](docs/roadmap/device-control/UDC-12-results-2026-10-31.md): Physical Board `R2` Approval (`GPIO0` = Approve, `GPIO14` = Reject; Opcode 13 `arg=5|6`, Status `kind=3 arg=4|5`; `R3` strictly phone-signed), Bidirectional Desktop Bridge (`selection.read` with secret redaction, `host.lock_screen`, `workspace.watch_task`), Zero-Config Local MCP Bridge (`AutoMcpBridge`: `mcp.list_servers` `R1`, `mcp.call` `R2`), Teachable Custom Workflows (`custom_workflow`), and Focus/Away Co-Pilot (`focus_session` & `away_guard`); `firmware/` `test_remote_mode` 7/7 PASS + `xuna_t_display_s3` build SUCCESS, `desktop/packages/xuna_xtp` 20/20 PASS, `desktop/` 23/23 PASS, `backend/` ruff/mypy 0 errors + `test_udc12_desk_copilot.py` PASS, `mobile/` actions tests 22/22 PASS |
| UDC-13 | S13.1–S13.5 Done on host — 2026-10-31; live LAN Peer-to-Peer Beam & desktop Accessibility trial pending | [UDC-13-results-2026-10-31.md](docs/roadmap/device-control/UDC-13-results-2026-10-31.md): Instant Active-Window Context (`window.active_context` `R1` with hard-denylist & secret redaction), Semantic Browser Co-Pilot (`browser.read_page` `R1` + `@playwright/mcp` detection), XUNA Beam Peer-to-Peer LAN Transfer (`beam.transfer` `R2`, SHA-256 + extension/path guard, `0 B` cloud payload), Atomic Batch Execution (`workflow.batch_steps` `R2` validate-all-before-run), and Reversible Action Ledger (`action.undo` `R1`); `0 B` firmware delta, `desktop/packages/xuna_xtp` 20/20 PASS, `desktop/` 24/24 PASS, `backend/` ruff/mypy 0 errors + `test_udc13_ambient_copilot.py` PASS, `mobile/` actions tests 23/23 PASS |
| UDC-14 | S14.1–S14.5 Done on host — 2026-10-31; live LAN Smart TV & Home Assistant hardware trial pending | [UDC-14-results-2026-10-31.md](docs/roadmap/device-control/UDC-14-results-2026-10-31.md): Zero-Config Smart TV LAN Discovery (`AutoTvScanner` & `tv.list_devices` `R1`), Smart TV Remote & App/Input Control (`tv.control` `R1` + 102-byte WoL Magic Packet, `tv.launch_app` `R2`), Cross-Screen Media Cast (`tv.cast_media` `R2` & `cast_to_tv` workflow), Smart Home Local Bridge (`AutoSmartHomeBridge`: `smarthome.list_entities` `R1`, `smarthome.control` `R2`, `UDC-T36` hard-denylist on `lock`/`alarm_control_panel`/`camera`/`garage_door`/`siren`), and Multi-Device Room Workflows (`cinema_mode` `R2`, `goodnight_mode` `R1`, `smartHomePresets`); `0 B` firmware delta, `desktop/packages/xuna_xtp` 20/20 PASS, `desktop/` 25/25 PASS, `backend/` ruff/mypy 0 errors + `test_udc14_smart_tv_home.py` PASS, `mobile/` actions tests 24/24 PASS |
| UDC-15 | S15.1–S15.5 Done on host — 2026-10-31; live desktop/phone symbiotic workflow trial pending | [UDC-15-results-2026-10-31.md](docs/roadmap/device-control/UDC-15-results-2026-10-31.md): Write-to-Clipboard Bridge (`clipboard.write` `R2`, `UDC-T37` secret redaction & zero content logging), Meeting & Call Controller (`meeting.status` `R1`, `meeting.control` `R1` + `action.undo`, `meeting_ready` `R1` workflow), Localhost Dev-Port Doctor & Cross-Device LAN Preview (`dev.ports` `R1`, `preview_on_phone` `R2` workflow, `UDC-T38`), Symbiotic System Vitals (`system.vitals` `R1`), and Morning Standup Workflow (`daily_standup` `R1`, `symbioticCopilotPresets`); `0 B` firmware delta, `desktop/packages/xuna_xtp` 21/21 PASS, `desktop/` 26/26 PASS, `backend/` ruff/mypy 0 errors + `test_udc15_symbiotic_copilot.py` PASS, `mobile/` actions tests 25/25 PASS |

## Symbiotic Evolution Roadmap (`SYM-1` → `SYM-4`) — 2026-10-31

Master plan: [XUNA_SYMBIOTIC_EVOLUTION_MASTER_PLAN.md](docs/roadmap/symbiotic-life/XUNA_SYMBIOTIC_EVOLUTION_MASTER_PLAN.md). Combines **Track H (Embodied Human Augmentation — `H1`..`H6`)** and **Track L (Living Digital Organism — `Pillars 1`..`6`)**.

| ID | Status | Scope & Deliverables |
| --- | --- | --- |
| `SYM-1` | Done on host — 2026-10-31; live desktop/phone trial pending (`0 B` firmware delta) | **Time-Travel Workspace, Universal Pocket & Dream Engine:** `workspace.capture_capsule`, `workspace.restore_capsule`, `workspace.list_capsules`, `pocket.push_item`, `pocket.list_items`, `pocket.transform_item` (`xuna_xtp` 38 → 44 tools; `22/22` PASS, `desktop/` `27/27` PASS) + Backend `DreamConsolidatorService` (NREM/REM Dream Vignette + Morning Curiosity Hook) & `CoRegulationEvaluator` (overwork empathy, breakthrough dopamine boost, reunion arc) + workflows `freeze_for_tonight` (`R1`) & `rehydrate_project` (`R2`) (`backend/` ruff/mypy 0 errors + `test_sym1_symbiotic_evolution.py` `3/3` PASS) + Mobile `WorkspaceCapsuleSummary`, `PocketItemSummary`, `DreamVignetteSummary`, `CoRegulationStateSummary` & `symbioticEvolutionPresets` (`mobile/` analyze 0 issues + `actions_test.dart` `26/26` PASS) |
| `SYM-2` | Done on host — 2026-10-31; live desktop/phone trial pending (`0 B` firmware delta) | **Autonomous Watchdogs, Executive Coach & Self-Evolving Workflows:** `watchdog.watch_process_or_port`, `watchdog.watch_resource_threshold`, `watchdog.list_and_clear`, `coach.decompose_overwhelm`, `meeting.desk_whisper_digest`, `habit.propose_workflow` (`xuna_xtp` 44 → 50 tools; `22/22` PASS, `desktop/` `27/27` PASS) + Backend `SerendipityEngine` ("Mảnh giấy nhớ của XUNA") & `HabitWorkflowMiner` + workflows `unstuck_coach` (`R1`), `watch_and_alert` (`R1`), `desk_whisper` (`R1`) (`backend/` ruff/mypy 0 errors + `test_sym2_watchdogs_coach_serendipity.py` `3/3` PASS) + Mobile `WatchdogAlertSummary`, `MicroStepCoachSummary`, `SerendipityNoteSummary`, `HabitMacroProposalSummary` & `symbioticSentinelPresets` (`mobile/` analyze 0 issues + `actions_test.dart` `27/27` PASS) |
| `SYM-3` | Done on host — 2026-10-31; live board/phone trial pending (`RAM 18.5%`, `Flash 60.3%`) | **Symbiotic Room, Epigenetic Phenotype & 2-Button Rhythm Tricks:** `xuna/visual/SymbioticRoom.h` (`EpigeneticPalette` 5-mode RGB565 tinting by `PetId` + dominant trait, `SymbioticRoomProps` 8×8 window micro-props `FocusLamp`/`DreamBubble`/`WatchdogBeacon`/`CoRegHeart`, `RhythmTrickDecoder` 3-beat `A-B-A`/`B-A-B`/`A-A-B` tricks & `TrickMasteryTracker` `L-D3` mastery) + `DisplayManager` & `main.cpp` integration (`firmware/` `test_remote_mode` `8/8` PASS, `xuna_core purity check: PASS`, `xuna_t_display_s3` build SUCCESS) + Mobile `SymbioticRoomStateSummary` & `RhythmTrickSummary` (`mobile/` analyze 0 issues + `actions_test.dart` `28/28` PASS) |
| `SYM-4` | Done on host — 2026-10-31; live multi-board proximity trial pending (`RAM 18.5%`, `Flash 60.3%`) | **XUNA-to-XUNA Social Ecology:** `xuna/social/SocialEcology.h` (8-byte `U0`-safe `SocialBeaconPacket` + `SocialEncounterEngine` with `-65 dBm` proximity gate, 5-min per-peer cooldown & temperament-driven `HarmoniousSpark`/`WarmNuzzle`/`ShyPeek` scenes; `firmware/` `test_remote_mode` `9/9` PASS, `xuna_core purity check: PASS`, `xuna_t_display_s3` build SUCCESS) + Backend `SocialEcologyService`, `SocialEncounterNote` & signed `SocialPostcard` (`backend/` ruff/mypy 0 errors + `test_sym4_social_ecology.py` `2/2` PASS) + Mobile `SocialEncounterSummary` & `SocialPostcardSummary` (`mobile/` analyze 0 issues + `actions_test.dart` `29/29` PASS) |
| `SYM-UI` | Done on host — 2026-10-31; live desktop/phone visual check pending (`0 B` firmware delta) | **Visual Symbiotic UI (`S-UI.1` & `S-UI.2`):** Mobile `HomeSymbioticLifeCard` (`home_symbiotic_life_card.dart`, exported from `widgets.src.dart`: Dream/Co-Regulation/Serendipity card, Workspace Time-Capsules & Universal Pocket card, 5-Minute Micro-Step Coach + Watchdogs + Habit Proposals card, and Symbiotic Room + 2-Button Rhythm Tricks + Social Encounters/Postcards card; `mobile/` analyze 0 issues + `actions_test.dart` `30/30` PASS) + Desktop `AgentWindowTab.symbiotic` (`"Cộng sinh"` tab in `DesktopAgentWindow` & `DesktopAgentController.refreshSymbioticState()` / `clearAllWatchdogs()`; `desktop/` analyze 0 issues + `28/28` tests PASS) |
| `SYM-LIVE` | Done on host — 2026-10-31; live multi-device trial pending (`0 B` firmware delta) | **End-to-End Interactive Symbiotic Wiring, Local Hive Persistence, Simulator Seeding & REST API (`S-LIVE.1`–`S-LIVE.4`):** Mobile interactive callbacks (`freezeWorkspaceForTonight`, `restoreWorkspaceCapsule`, `transformPocketItem`, `clearActiveWatchdogs`, `acceptHabitMacroProposal`), `AppHive` persistence (`xuna_symbiotic_state_v1`) & `seedSimulatorSymbioticStateIfEmpty()` + Desktop shared `dispatcher.symbioticService` & quick-action buttons (`captureQuickWorkspaceCapsule`, `pushQuickPocketSnippet`) + Backend REST endpoints (`POST /v1/symbiotic/dream-consolidate`, `POST /v1/symbiotic/unstuck-coach`, `POST /v1/symbiotic/social-encounters`) |
| `VOICE-WS` & `PE-4` Host Acceptance | Done on host — 2026-10-31; physical phone/board trial pending | **Voice WebSocket `WS-3` VAD & Host Wake + `PE-4` Host Acceptance:** Backend `compute_pcm16_rms` & server-side PCM16 RMS VAD (`vad.start` / `vad.end` when `mode == "vad"`) + Mobile `VoiceWsHostWakeRequest`, `VoiceWsVadStart` & `VoiceWsVadEnd` parsing/handling + Firmware `PersonalityShadow` chat spam test (`shadow_chat_spam_shifts_affect_immediately_but_trait_requires_days`, `16/16` PASS) + Backend provider-switch parity test (`test_pe4_switching_ai_providers_produces_identical_personality_context`, `13/13` PASS) |
| `OMNIFORGE` (`FORGE-1`–`FORGE-4`) | Done on host — 2026-11-02; live customer portal trial pending (`0 B` firmware delta) | **Universal Citizen Skill & Personal Mini-App Synthesis:** 5 new XTP tools (`forge.synthesize_skill` `R1`, `forge.run_skill` `R2`, `forge.list_and_manage` `R1`, `teach.record_session` `R1`, `forge.extract_invoices_to_sheet` `R1`; `xuna_xtp` 50 → 55 tools, `22/22` PASS) + Desktop `AutoSymbioticService` sandboxed execution, extension allowlist & `ReversibleActionLedger` integration + «Xưởng Kỹ Năng XUNA · OmniForge» UI (`desktop/` analyze 0 issues + `28/28` PASS) + Backend `OmniForgeSynthesizerService`, `POST /v1/symbiotic/forge-skill` & workflows `forge_invoice_harvester` (`R2`) / `teach_and_compile` (`R1`) (`backend/` ruff/mypy 0 errors + `503/503` pytest PASS) + Mobile `ForgedSkillSummary`, `InvoiceSheetSummary`, `omniForgePresets` & `HomeSymbioticLifeCard` OmniForge section (`mobile/` analyze 0 issues + `actions_test.dart` `32/32` PASS) |
| `CLAWPULSE` (`CLAW-1`–`CLAW-4`) | Done on host — 2026-11-02; live customer trial pending (`0 B` firmware delta) | **OpenClaw-Inspired Upgrades (SKILL.md Bridge, Self-Healing Skills, Zero-Token Heartbeat, A2UI Live Canvas & Lane-Based Queue):** 4 new XTP tools (`skill.markdown_bridge` `R1`, `skill.record_correction` `R1`, `heartbeat.configure_and_tick` `R1`, `canvas.present` `R1`; `xuna_xtp` 55 → 59 tools, `22/22` PASS) + Desktop `HostToolDispatcher` Lane-Based Concurrency (`ParallelReadLane` vs `SerialActionLane`) & `DesktopAgentWindow` ClawPulse UI (`desktop/` analyze 0 issues + `28/28` PASS) + Backend `ClawPulseService`, `POST /v1/symbiotic/claw-pulse` & workflow `claw_heartbeat_patrol` (`R1`) (`backend/` ruff/mypy 0 errors + `504/504` pytest PASS) + Mobile `HeartbeatStatusSummary`, `LiveCanvasSummary`, `claw_heartbeat_patrol` preset & `HomeSymbioticLifeCard` ClawPulse section (`mobile/` analyze 0 issues + `actions_test.dart` `33/33` PASS) |
| `XUNASCRIPT UNIVERSAL` (`UNIV-1`–`UNIV-4`) | Done on host — 2026-11-02; live multi-domain trial pending (`0 B` firmware delta) | **XunaScript Universal Composable Engine (8 Atomic Primitives & 100% Real `dart:io` Disk/Data I/O):** `pipeline.execute_universal` (`R2`, `xuna_xtp` 59 → 60 tools, `22/22` PASS), 8 Universal Atomic Primitives (`source.filesystem`, `source.web_http`, `parse.universal`, `transform.pipeline`, `file.batch_ops`, `export.artifact`, `sensor.hash_delta`, `canvas.dynamic_a2ui`), real CSV/TSV/JSON/XML/CV/Log parser, real 2-table Join & Discrepancy Reconciler (`khop_100` / `lech_gia_tri` / `thieu_du_lieu`), real Disk Exporter (`.csv` with UTF-8 BOM `[0xEF, 0xBB, 0xBF]`, `.json`, `.md`, `.html`), real `File.renameSync` batch renamer with 1-click Undo, real SHA-256 directory/content delta sensor (`desktop/` analyze 0 issues + `28/28` PASS), Backend multi-domain synthesizer (`hr_cv_scanner`, `ecommerce_price_radar`, `content_news_digest`, `media_batch_renamer`, `spreadsheet_reconciler`, `smart_file_janitor`, `web_harvest_invoices`, `document_to_sheet`, `lead_harvester`, `custom_automation`; `backend/` ruff/mypy 0 errors + `504/504` pytest PASS), and Mobile universal domain synthesis & dynamic A2UI surfaces (`kanban_board`, `metric_cards`, `diff_reconcile`, `data_table`; `mobile/` analyze 0 issues + `actions_test.dart` `33/33` PASS) |
| `COLOR THEMES` (`THEME-1`–`THEME-4`) | Done on host — 2026-11-02; board upload optional (`0 B` Flash/RAM size delta) | **7 Official XUNA Color Themes, 5-Role Sprite System & Dual Theme Experience:** Configurable palette data (`highlight`, `hair`, `body`, `shadow`, `outline`) in `firmware/assets/color_themes.json` & `mobile/lib/shared/themes/xuna_color_themes.dart` (`01 Green Edition` [Default], `02 Forest Mint`, `03 Seafoam`, `04 Lavender Dream`, `05 Sunny Gold`, `06 Sky Blue`, `07 Berry Candy`), `generate_color_theme_sprites.py` + regenerated 128 base & 64 Track A frames + `XunaThemePalette::applyThemeRgb565` / `particleFor` / `autoThemeForPersonality` / `SymbioticRoomProps::colorFor` in `SymbioticRoom.h` (`test_remote_mode` `9/9` PASS), 7×4 theme PNGs + default Green Edition GIFs/PNGs + `AppXunaPet(themeId: ..., showAccentParticle: true)`, and Interactive 7-Theme 5-Swatch Picker + Epigenetic Auto-Theme Toggle in `HomeSymbioticLifeCard` / `HomeActionsService` / `HomePage` (`mobile/` analyze 0 issues + `actions_test.dart` `33/33` PASS) |
| `CLAWWORKSHOP` (`WORKSHOP-1`–`WORKSHOP-4`) | Done on host — 2026-11-02; live customer trial pending (`0 B` firmware delta) | **Deep OpenClaw Skill Workshop Parity & Upgrade:** `skill.workshop_sync` (`R1`: `sync_to_disk` writing `<workshopFolder>/<skillId>/SKILL.md` + `recipe.json`, `hot_reload_from_disk` with `containsForbiddenSkillMarkdownPattern` verification, `rollback_version`, `compact_index` Progressive Disclosure) & `skill.chain_and_test` (`R2`: multi-skill DAG pipe chaining with real JSON row piping across steps, `{{variable}}` template interpolation + `isSafeTemplateParameterValue`, dynamic 4-point automated self-test bench, and `autoTriggerOnDelta` Heartbeat auto-execution; `xuna_xtp` 60 → 62 tools, `22/22` PASS, `desktop/` `28/28` PASS, `backend/` `POST /v1/symbiotic/workshop-chain` + `test_omniforge_skill_synthesis.py` `5/5` PASS, `mobile/` `actions_test.dart` `33/33` PASS) |
| `CLAWMIND & AUTONOMY` (`MIND-1`–`MIND-4`) | Done on host — 2026-11-02; live customer trial pending (`0 B` firmware delta) | **3-Tier Markdown Memory Vault & Pre-Compaction Flush (`memory.markdown_vault` `R1`: `XUNA_SOUL.md`, `OWNER_PROFILE.md`, `MEMORY_JOURNAL.md` with secret scrubbing & 2-way disk sync), Semantic Browser ARIA Snapshot (`browser.semantic_snapshot` `R1`: `[ref=e1..eN]` actionable element tree with password redaction & 75–95% token reduction), Isolated Background Sub-Agent Spawner (`subagent.spawn_and_poll` `R1`: independent token budget + journal distillation), and Autonomous Cron & Lifecycle Hooks (`schedule.cron_and_hooks` `R1`: `cron_daily`, `on_morning_wake`, `on_file_drop`, `on_before_sleep`, `on_git_commit`)** (`xuna_xtp` 62 → 66 tools, `22/22` PASS, `desktop/` `28/28` PASS, `backend/` `POST /v1/symbiotic/claw-mind` + `test_omniforge_skill_synthesis.py` `6/6` PASS, `mobile/` `actions_test.dart` `33/33` PASS) |
| `ZERO-TOKEN SUB-AGENT SWARM` (`SWARM-1`–`SWARM-4`) | Done on host — 2026-11-02; live customer trial pending (`0 B` firmware delta) | **Zero-Token Multi-Specialist Sub-Agent Swarm, Role-Scoped Primitive Allowlist, Shared Blackboard & Critic Verifier (`subagent.spawn_and_poll` `R1` upgrade):** Auto-decomposes compound goals via `decomposeGoalIntoSpecialistSwarm` into 4 specialist roles (`scout_harvester` [strictly Read-Only], `analyst_reconciler`, `executor_organizer`, `critic_verifier` [strictly Read-Only]), enforces `isPrimitiveAllowedForSubagentRole` (`subagent_role_forbidden`), runs deterministic local CPU `XunaScript` workers (`llmTokensUsed: 0`, saving ~88% main-chat context tokens), shares intermediate facts via `_sharedBlackboard` (`read_blackboard`), and verifies arithmetic/schema accuracy (`criticPassed: true`, `criticConfidenceScore: 98`) (`xuna_xtp` `22/22` PASS, `desktop/` `28/28` PASS, `backend/` ruff/mypy 0 errors + `test_omniforge_skill_synthesis.py` `6/6` PASS, `mobile/` `actions_test.dart` `33/33` PASS) |

## UDC-18 Clawbot Upgrade Completion & Post-UDC-18 Next Actions — 2026-11-15

Plan & wave records: [UDC-18-clawbot-upgrade-plan.md](docs/roadmap/device-control/UDC-18-clawbot-upgrade-plan.md) and Wave B–E results (`UDC-18-wave-b..e-results-2026-11-15.md`). All 5 waves (Wave A → E) are **Implemented and Host-Verified** (`1,914` automated tests passing across `mobile` 605, `xuna_xtp` 115, `desktop` 194, `backend` 1,000; 0 lint/analyzer/mypy errors).

| ID | Status | Task / Priority Order | Evidence / Next Action |
| --- | --- | --- | --- |
| `UDC-18` (A–E) | Done on host — 2026-11-15; live multi-device trial pending | Complete 5-wave Clawbot upgrade: CU Session Trust Envelope + `0020_approval_scopes` (Wave A), OS Native App Bridge `native.*` + CDP/Playwright `web.*` (Wave B), Multimodal Vision `ui.observe_hybrid` + HiDPI normalized coordinates & RFC 8785 JCS (Wave C), `AutonomousJob` durable runner `0021_autonomous_jobs` + fail-closed Planner/Compactor + real MCP/Forge (Wave D), and Mobile Mission Card + Live Job Controls + Host Policy RPC/UI + Compact Chat UI (Wave E) | [UDC-18-wave-e-results-2026-11-15.md](docs/roadmap/device-control/UDC-18-wave-e-results-2026-11-15.md) |
| `UDC18-LIVE-1` | Done on Mac — 2026-11-16 | **PostgreSQL Migrations & Full DB Test Suite (Mac / Server):** Upgraded `xuna_local` `0019 -> 0020 -> 0021 (head)`, fixed `HostModel` seed in `test_autonomous_job_store_postgres.py` & path in `test_wave_c_backend.py`, verified **`1,093 passed, 0 skipped, 0 failed`** against PostgreSQL `xuna_test`, wired chat-accessible `autonomous_job` tool, started `uvicorn` on `0.0.0.0:8000` (`192.168.2.11:8000`) | See [PROCESS.md](PROCESS.md) 2026-11-16 entry |
| `UDC18-LIVE-2` | Done on Mac — 2026-11-16; TCC toggle pending owner click | **Desktop Agent Rebuild & Live Policy/Bridge Wiring (Mac):** Wired real `CdpBrowserEngineProvider` HTTP+WS CDP, macOS `CGWindowListCreateImage` JPEG capture + Retina DPR/bounds + `click_point`/`drag_points` (`197/197` desktop + `115/115` `xuna_xtp` PASS), updated `/Users/xthao28/Applications/XUNA.app` & `host_grants` (`R3`), verified `Xuans MacBook Pro` online with **91 tools** | Owner re-toggles Accessibility & Screen Recording in macOS Privacy after ad-hoc rebuild |
| `UDC18-LIVE-3` | In progress — **Priority 1c (Ready for Owner Live Test)** | **Mobile Rebuild & Live E2E Scenarios (iPhone / Android):** Owner built `mobile/` (`a42ed83`) on secondary machine; ready to run against `http://192.168.2.11:8000` with `UDC-19` host upgrade: (1) 1-step `notes.*` / `calendar.*`, (2) universal `app.launch(openTarget)` + `input.click(clickCount/hover/menuPath)` + `ui.observe_hybrid` with minimal R3 prompts, (3) multi-step `autonomous_job` surviving >15 s phone screen lock + `Mission Card` 1-tap P-256 sign + `Pause / Steer / Cancel`, (4) `HostDetailSheet` `Strict / Standard / Autopilot` & `denyApps` live toggle | Record real-device latency & prompt counts in `PROCESS.md` |
| `UDC-19` | Done on Mac — 2026-11-19; live iPhone trial & Windows C++ build check pending | **Universal App Intelligence & Clawbot OS Interaction Upgrade (`xuna_xtp`, `desktop/`, `backend/`):** Sub-300ms preflight (5 → 2 AX scans, `0.25s` AX timeout, `1.0s` BFS deadline, live `exactFocusedRole`), 120-node focus-prioritized AX tree + zero `spotify:search:` hardcoding + fixed `stale_ref` vs `no_change` hints, universal `$HOME`-sandboxed `app.launch(openTarget)`, and `input.click(clickCount, button, hover, menuPath)` (`xuna_xtp` `116/116`, `desktop` `201/201` + macOS build, `backend` `1,096/1,096` PostgreSQL pytest) | See [PROCESS.md](PROCESS.md) 2026-11-19 entry; owner re-toggles TCC once after `XUNA.app` rebuild |
| `UDC-20` (`M0`–`M5`) | Iteration 3 code & tests Done on Mac — 2026-11-20; post-fix live GUI 6-gate re-run pending screen unlock (pre-Iter-3 Run 3 passed 6/6) | **Control Overhaul (`backend/`, `desktop/packages/xuna_xtp`, `desktop/`, `desktop/macos/`):** M0 4-tier ladder & `MAX_CATALOG_TOOLS = 36`, M1 macOS `MainThreadGuard`/queue split/`ScanBudget`/Apple Development Debug signing (`NSD762MWV7` / `KQJJ938PDZ`, `3818FF892CD6535AC045F90FF7CE11EC4A83BE4E`), M2 `AppLaunchTool` fix + full-catalog parity, M3 RAM-only `CGContext` SoM (`ui.observe_hybrid`), M4 CU lifecycle + `XUNA_DEV_HOST_TOOLS=1`, Tier-5 hardening + Iteration 3 Verification Wave fixes (`AuditLogStore` write queue, `hitTestNodeAtCoordinates` post-clamp check, `active_cu_session_prompt_note` injection hardening, `clampUtf16Safe`, `openai_compatible.py` mid-stream no-retry + 8 KiB quota read, `_MANIFEST_CACHE` eviction, conditional `current_owner` commit, `captureScreen` SoM coalescing, `is_hard_denied_target` tokens, `idempotency.py` rollback restore): `xuna_xtp` `134/134`, `desktop` `232/232`, `RunnerTests` `17/17`, `backend` `1,177 passed / 0 failed` (`xuna_test`), rebuilt & signed `XUNA.app` (`02:48:41+07:00`) passed `--preflight-check` & Gate 2 Part A (headless) (`live GUI gates 1–6` blocked by `CGSSessionScreenIsLocked=true` pending owner screen unlock; prior pre-Iter-3 Run 3 passed `6/6`) | See [PROCESS.md](PROCESS.md) 2026-11-20 entry; clean wrap-up shutdown completed (`uvicorn` `:8000` & XUNA-opened apps stopped) |
| `MESH-M1` | Done on host — 2026-11-21 | **Spatial Device Mesh Spec, ADR-0016 & Byte-Identical XTP Golden Fixtures:** [XUNA_SPATIAL_DEVICE_MESH.md](docs/architecture/XUNA_SPATIAL_DEVICE_MESH.md), [ADR-0016-spatial-device-mesh.md](docs/decisions/ADR-0016-spatial-device-mesh.md), [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) (`512 KiB`, `linux`, `xuna/presence`, `xuna/resources`, `xuna/focusRequest`), `backend/tests/fixtures/xtp` ↔ `desktop/packages/xuna_xtp/test/fixtures/xtp` | `diff -r` exit `0` (byte-identical); `0 B` firmware delta |
| `MESH-M2` | Done on host — 2026-11-21; live multi-host trial pending | **Brain Mesh Core (`backend/`):** Migration `0022_spatial_device_mesh.py`, RAM-only `HostTwin` + `[HOST_ROSTER]`, `MeshPreRouter` (`targetHostId`, `/may`, `/follow`, `@tag`, `PendingIntent` 120s, `HostFocusState`), `job_runner.py` hard `pinned_host_id` & scoped `catalog.py`, `mesh_scoring.py` (`R0–R3`) + `habit_learner.py` (`γ = 0.85`), `MeshProber` (`mesh__status`, `mesh__find_resource`), HTTP/SSE/WS mesh routes & events | `ruff` 0, `mypy` `0/255`, `test_architecture.py` PASS, `orchestrator.py` `+3` net LOC, `workflows.py` `0` diff |
| `MESH-M3` | Done on host — 2026-11-21; Windows C++ MSVC & Linux live runtime pending (H8) | **Live Presence, Resource Digest & Focus Hotkey (`xuna_xtp/`, `desktop/`):** XTP mesh frames & `"linux"`, macOS Swift `<5ms` probe (`XunaHostPlugin+Presence.swift` + `RunnerTests`), Windows C++ probe (`xuna_win_presence.h` + SMTC fallback & `"system_settings"`), `SubnetHashCalculator` (`500 ms` timeout), `ResourceDigestBuilder` (path-free, canonical sort), `PresenceCoordinator`, tray `"Gọi XUNA sang máy này"` + `Follow Me` + hotkey | `xuna_xtp` `154/154`, `desktop` `266/266`, `RunnerTests` `29/29`; Win C++ static-only on macOS (H8) |
| `MESH-M4` | Done on host — 2026-11-21; live multi-host trial pending | **Cross-Machine Superpowers (`backend/`, `desktop/`):** `cross_host_pipelines.py` + desktop handlers: Universal Clipboard (`AKIA`/`ASIA` parity), Tab/Workspace Teleport, Smart Fan-out (`smart_pause_media`, `fleet_vitals`, `fleet_git_status`), WoL deferred queue (`max 3`, `180s` TTL), Battery Advisor, unified `MissionEnvelope` | Verified in `backend/` & `desktop/` suites (`0` errors) |
| `MESH-M5` | Done on host — 2026-11-21; Flutter `3.47.9` (`macOS >= 14.0`) & physical phone trial pending (H8) | **Mobile Spatial Focus UX (`mobile/`):** Clean Architecture + `locales.g.dart` (`1010/1010` `vi_VN`/`en_US`), `HomeSpatialFocusService` (`_focusEpoch` + `_refreshEpoch`), `HomeFocusBar`, 1-tap ranked `ask_target` chips, `HomeMissionApprovalCard` (OS icon/color/`targetReason`/2-tier E-Stop), `HostDetailSheet` edit (`409`), `RoutingHabitsSheet`, `VoiceWebSocketDataSource` + `CloudTurnContext`, `LocalSubnetHashProviderImpl` | `mobile` `654/654` (`3.32.8 --no-pub` on `macOS 12.6`), `pubspec.lock`/`.fvmrc` clean |
| `MESH-M6` | Done on host — 2026-11-21; live multi-device trial pending | **E2E Tiers 1–4, Tier 5 Adversarial Hardening & Repo Audit:** `128/128` `TEST_READY.md` E2E + L10n PASS (`84/84` `e2e_mesh/`, `11/11` `xuna_xtp`, `17/17` `desktop`, `13/13` `mobile` + `3/3` L10n); all Challenger 1/2 & Reviewer Tier 5 gaps resolved (incl. `_run_smart_pause_media` mixed `denied`+`offline`/`timeout`, `unsupported`, and `[idle, probe_failure]` fail-closed & `MissionStep` consistency) + verified sequentially: `backend` `1,419 passed`, `xuna_xtp` `154 passed`, `desktop` `266 passed`, `RunnerTests` `29 passed` (note pre-existing `agent.lock` race if live `XUNA.app` is open, H8), `mobile` `654 passed`, `diff -r` `0`, `0 B` firmware delta | See [PROCESS.md](PROCESS.md) 2026-11-21 entry |
| `AI-TUNE-1` | Pending — **Priority 2** | **Live Tool-Routing Tuning & Final AI Provider Selection (`D11a`):** Audit real LLM tool selection (`native.*` vs `web.*` vs `ui.observe_hybrid`), refine prompts in `orchestrator.py` if needed, and run `backend/scripts/text_benchmark.py` toward closing `D11a` | Requires owner provider/cost review (`AGENTS.md` §3 `D11a` / `D19`) |
| `MAC-NAT-1` | In progress — S17.2 (`focusedRole`) Done on Mac 2026-11-19; S17.4 (`nativeId`) Pending | **macOS Native Accessibility Focus & Stable IDs (`UDC-17` S17.2 & S17.4):** Live `exactFocusedRole` implemented & wired (`XunaHostPlugin+AppsAndContext.swift` + `computer_use_session_manager.dart`); OS-native stable AX element IDs (`S17.4`) remain open | Requires Accessibility permission check on live windows |
| `HW-BOARD-1` | Pending — **Priority 3b** | **Physical `T-Display-S3` Board & Symbiotic Trial (`firmware` `f385feb`):** Confirm LCD visuals, 2-button physical `R2` approval (`UDC-12` S12.1, keeping `R3` phone-signed), and multi-day `PE-3`/`PE-4` personality & routine observation | Physical board + phone over BLE |






## Trust & Fluency upgrade plan (Proposed) — 2026-11-26

Proposed, not approved: [XUNA_UPGRADE_PLAN_2026-11-26.md](docs/roadmap/XUNA_UPGRADE_PLAN_2026-11-26.md). P0 Wave 3 debt → P1 cheap honesty wins (U3–U5) → P2 Wave 4 draft workspace and effect-bound approval (F1, ADR-0019) → P3 cryptographic pet approval (F3) → P4 declarative capability adapters and manifest-only Foundry → P5 personal eval lab. Owner decisions D1–D10 are listed there. "Current priority" above is unchanged until the owner approves.

## Wave 5 Practical Utility Plan (`W5-1`–`W5-5`) — 2026-11-27

Approved plan (`D1–D9`, 2026-11-27): [XUNA_WAVE5_UTILITY_PLAN_2026-11-27.md](docs/roadmap/XUNA_WAVE5_UTILITY_PLAN_2026-11-27.md), governed by [XUNA_SECURITY_AND_TEAMWORK_RULES.md](docs/architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md) (`S1–S7`, `T1–T6`).

| ID | Status | Task | Evidence / Next Action |
| --- | --- | --- | --- |
| `W5-1` | Done on host (`M0`–`M5`) — 2026-11-27; physical device/FCM/Gradle/Xcode/macOS checks pending (`H8`) | **Away-from-Desk Loop:** BLE-decoupled Remote Chat + opt-in local chat history (`D1`, `<= 100` msgs, local-only under `U0`) + content-free FCM Push (`S1`: `notifications/`) + Ephemeral Artifact Transfer (`S2`: `fs.export_artifact`, `artifacts/`, `FsArtifactExporter`, `HomeArtifactAttachmentCard`) | Windows host sequential checks PASS (`backend` `1,712 passed` incl. `e2e_w5_1/` `14/14` / `ruff` `0` / `mypy` `0/362` + `0/7`, `xuna_xtp` `305/305`, `desktop` `443/443`, `mobile` `791/791`, `check_code_health.py` `0` layers, `0` baseline growth, `firmware/` `0` diff) |
| `W5-2` | Done on host (`M0`–`M2` + Victory Audit remediation `H1`/`H3`/`H7`/`H8`) — 2026-11-28; live external vision LLM & physical iOS/Android camera/gallery/EXIF checks pending (`H8`) | **Multimodal Images & Hardened Docs (`S3`, `S6`, `ADR-0023`):** Migration `0026_consent_u3m` (`U3M` `conversation_media` + `knowledge_documents.media_type` `String(128)`), `ImagePart`, `10 MiB` unified doc limit, hardened PDF/DOCX/XLSX parsers (`pypdf==7.2.0`, `python-docx==1.2.0`, `openpyxl==3.1.5`, `defusedxml==0.7.1`), `openai_vision` + `POST /v1/conversations/{petId}/multimodal-turns` (zero raw retention, `<untrusted_document>`, `H6` camera honesty), mobile `ExifStripper` + `image_picker: 1.2.4`/`file_picker: 11.0.3` + `U3M` consent + quick actions (`_resolveOnlineDesktopHost` fail-closed multi-host/focus `H3`, `ChatTurnOutcome` strict `ActionExecutionStatus.ok` gating for `markPcSaved` `H1`) + `locales` (+3 synced keys) + 7 `H7` PC-save test cases in `home_m2_multimodal_integration_test.dart`, `e2e_w5_2/` (`14` tests) | Post-fix mobile checks: `dart format` 0 diff, `analyze` `0`, `code_budget_cli` PASS (`0` baseline diff), targeted `15/15` PASS, sequential `-j 1` **`832/832` PASS (`01:50`)**, `check_code_health.py` PASS (`115/68/180/326/0 layers`); prior untouched-repo Victory Audit runs: `backend` (`alembic` `0026`, `ruff check` `0`, `mypy src` `0/376`, `mypy e2e_w5_2` `0/7`, `e2e_w5_2` `14/14`, full `pytest` `1,782 passed, 1 failed` at pre-existing WS teardown race `test_http_self_enroll_and_action_result_with_output` [standalone `6/6` PASS `2.52s`, earlier `1,783/1,783`]), `xuna_xtp` `305/305`, `desktop` `443/443`, `firmware/` `0` diff |
| `W5-3` | `Implemented` & `Validated (Host)` (2026-11-28/29, uncommitted); physical phone audio & live Groq ASR/LLM pending (`H8`); Desktop loopback deferred (`ADR-0024`) | **Long Audio & Meeting Capture (`S4`, `U3V`, [ADR-0024](docs/decisions/ADR-0024-long-audio-meeting-capture-and-minutes.md)):** Zero DB migration; `backend/modules/meetings/` (`<= 90m`, `<= 60s`/`4 MiB` chunks, 1 active/owner, immediate `bytearray` zeroing + volatile RAM buffer purge on finalize/cancel/TTL/shutdown, `<untrusted_meeting_transcript>` `S6` + `tools=()`, explicit `missingSegments` on ASR failure `H1`/`H2`); `mobile/features/meetings/` (15s mic preserved, dedicated "Ghi họp / Ghi dài" + `MeetingConsentReminderDialog` + non-dismissible `MeetingRecordingBar` + integer-ms `MeetingTimelineTracker` + `45–60s` chunk rotation & delete + `MeetingMinutesSheet` 1-tap `U4` Knowledge / `H1`+`H3` PC Markdown save + 49 locale keys) | Phase W5-3 gate PASS (`backend` W5-3 scope `91 passed` incl. `e2e_w5_3/` `7` tests on PostgreSQL `xuna_test`, `mobile` `+54` targeted tests, `check_code_health.py` PASS); M4 post-docs full sequential run next |
| `W5-4` | `Implemented` & `Validated (Host)` (2026-11-28/29, uncommitted); physical FCM/APNs push & ESP32-S3 P-256 cosign + Chat-turn `schedule_proposal` SSE emitter pending (`H8`) | **Durable Workflows & Safe Schedules/Watchers (`S5`, [ADR-0025](docs/decisions/ADR-0025-scheduled-jobs-watchers-and-durable-workflows.md), [Migration 0027](backend/migrations/versions/0027_durable_workflows_and_schedules.py)):** PostgreSQL `SqlBoardWorkflowSlotRepository` & `SqlCustomWorkflowRepository` (`workflows.py` `0` diff); `modules/schedules/` (cron `>= 15m`, 400-day DST guard, `max_steps <= 15`, `ZoneInfo`, `FOR UPDATE SKIP LOCKED`, `unattended=True` + `unattended_guard.py` blocking `R3` even with `autopilot` -> `AWAITING_R3_CHECKPOINT` + `WakeInbox` + content-free `S1` push respecting `quiet_hours.py` `22:00–07:00`, `dedupe_hash`, 3-error circuit breaker); `mobile/features/schedules/` (`SchedulesPage`, `ScheduleProposalCard` `D6`, `HomeScheduleProposalSlot`, `HomeScheduleService`, 54 locale keys) | Phase W5-4 gate PASS (`alembic` `0027`, `backend` W5-4 scope `542 passed` live during `22:24–22:26 ICT` quiet hours incl. `e2e_w5_4/` `7` tests, `mobile` `+32` targeted tests, `check_code_health.py` PASS); M4 post-docs full sequential run next |
| `W5-5` | `Implemented` & `Validated (Host)` (2026-11-28/29, uncommitted); live `Brave Search`/`SearXNG` network, physical FCM/APNs, ESP32-S3 `GPIO0` `F3` cosign & real POSIX `chmod 0600` run pending (`H8`) | **SSRF-Safe Web Retrieval (`S6`, `D8`) & Local Hardware Safety Gate (`S7`, `F3`, [ADR-0026](docs/decisions/ADR-0026-backend-web-grounding-and-local-hardware-safety-gate.md)):** `backend/modules/web_grounding/` (`SsrfGuard` + `SafeHttpFetcher` IP-pinning/3-redirect/header-strip/2 MiB/10s, `Brave Search`/`SearXNG` fail-closed `web_search_not_configured`, `<untrusted_web_content>` + citations, no-host SSE/WS wiring via `web_tools_bridge.py`) + `external_gate_routes.py`/`external_gate_service.py` (`wait_slice`, F3 6-digit challenge, `S1` push, volatile RAM store); `xuna_xtp` `LocalSafetyGatePolicy` (`enabled=false` default, local-only `host-policy.json`); `desktop/features/safety_gate/` (`127.0.0.1`, `0600`/Windows `icacls` token, `ExecCommandClassifier`+`FsPathGuard` Hard-Deny, `<= 60s` fail-closed, `SafetyGatePolicyCard`, `desktop/tool/xuna_safety_gate_hook.py` `79` LOC); Mobile `HomeExternalGateBadge`, `HomePetCosignBox`, `HomeActionApprovalSheet`, `HomeExternalGateCoordinator`, `PushNotificationType.externalGateApprovalPending` | Phase W5-5 Wave 2/3 gate PASS (`xuna_xtp` `310/310`, `desktop` `463/463`, `mobile` `914/914`, `backend` W5-5 Wave 2 `121+22` PASS & Wave 3 full `pytest` `2,022 passed, 1 failed` at pre-existing WS teardown race `test_http_self_enroll_and_action_result_with_output` [standalone `1/1` PASS `2.49s`], `6/6` XTP fixtures byte-identical, `firmware/` `0` diff, `0` layers); M4 post-docs full sequential run next |

### Wave 5 M4 + Post-Audit Usability Checkpoint — 2026-12-01

- **Status (`AGENTS.md` §3 vocabulary):** Phases `W5-1` through `W5-5` plus all 4 post-Wave-5 usability upgrades (Desktop Safety Gate Claude Code adapter + `autoAllowCommands` UI, Mobile Meeting Android `FOREGROUND_SERVICE_MICROPHONE` / iOS `audio` background mode / interruption gap guard / app-root `MeetingGlobalRecordingOverlay`, Backend+Mobile `schedule__propose` SSE natural-language proposal card, and Backend+Mobile explicit `XUNA_TEXT_SUPPORTS_VISION` / `XUNA_VISION_*` / `GET /v1/conversations/capabilities` fail-closed vision gating) are **`Implemented`** and **`Validated (Host)`** on Windows 11 + PostgreSQL 16 `xuna_test` (committed locally on `dev`: `backend/` `7858368`, `desktop/` `7e45be3`, `mobile/` `6c6c03d` + parent gitlinks; not pushed per `H9`).
- **Host Verification Totals (2026-12-01):** `backend` `2,075/2,075` (`alembic 0027`, `ruff 0`, `mypy 0/450`, budget PASS; 2 pre-existing Windows timing flakes verified standalone), `xuna_xtp` `314/314`, `desktop` `476/476` + `desktop/tool/tests` `10/10`, `mobile` `957/957` (`951` full + `6/6` standalone `notifications_repository_impl_test.dart`) + `assembleDevDebug` APK build PASS, `scripts/check_code_health.py --check --top 5` PASS (`0` layers, `+0` baseline, `firmware/` `0` diff, `workflows.py` `0` diff).
- **Open before physical acceptance (`Rule H8`):** Physical iOS/Android phone lock-screen meeting recording & interruption/Bluetooth checks, real FCM/APNs push & ESP32-S3 `GPIO0` `F3` cosigning, live Claude Code CLI + `xuna_desktop.exe` session, live external Vision/LLM/Groq/Brave/SearXNG calls, POSIX `chmod 0600` run on macOS/Linux, deferred Desktop audio loopback (`ADR-0024`), and Mobile Voice-WS `schedule_proposal` client parsing (backend WS emits it; mobile `VoiceWebSocketDataSourceImpl._handleIncoming` frozen at `0` budget headroom).