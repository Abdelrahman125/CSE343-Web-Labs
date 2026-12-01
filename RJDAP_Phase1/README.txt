ASTER DISPATCH v1 - CSE361 PROJECT 2 - PHASE 1
================================================
STATUS: Working baseline package. Team review and online video upload required.
Authoring assistance: prepared with AI assistance; team must understand, adapt,
and take responsibility for its design and follow course disclosure rules.

TEAM
Abdelrahman Emad - 24P0026
Other names and student IDs: [ADD TEAM MEMBERS]
Group / section / team name: [ADD DETAILS]

REQUIRED ONLINE DEMO LINK
[ADD YOUR UPLOADED VIDEO LINK HERE BEFORE LMS SUBMISSION]
Included file: demo/Phase1_Demo_5min.mp4
It is a five-minute captioned walkthrough using actual baseline logs and results,
without audio. It includes a recorded packet-log replay, not a live screen capture.
Review it, optionally record your own narration/live screen demo, upload your
chosen video to your video host or Drive, enable "anyone with the link can view",
test the link in a signed-out/private window, and paste that link above.
No online upload or viewing permission has been configured by this package.
The local MP4 is a supporting asset; submit the online link inside README.txt.

1. REQUIREMENTS
Python 3.9+; only standard-library modules for the application and tests.
No pip packages required to run server, worker, baseline or tests.
Developed and tested on Linux with Python 3.12.14. Portable socket/subprocess
APIs are used; Windows has not been executed in this environment.

2. FASTEST RUN (Windows or Linux)
Extract the ZIP. Open a terminal in RJDAP_Phase1 (where this README lives).
Windows:
    py -3 run_baseline.py --out results/my_baseline
Linux/macOS:
    python3 run_baseline.py --out results/my_baseline
If your system command is python, use python in place of py -3/python3.

Default: 5 repetitions, 1 dispatcher + 4 workers, 1000 tasks each.
The script launches and stops every process. Each run uses an available UDP
loopback port and a unique deterministic run ID (361001 through 361005).
It fails on incorrect answers, missing tasks, duplicate baseline computation,
nonzero process exits or startup failure. It preserves logs and measurements.
Use a NEW --out folder for each execution; existing evidence is not overwritten.

Short demonstration:
    python3 run_baseline.py --runs 1 --tasks 20 --out results/demo20
This is a quick exchange demo, not the required 1000-task measurement.

3. MANUAL RUN (five terminals, same directory)
Terminal 1:
    python3 server.py --host 127.0.0.1 --port 39061 --tasks 1000 --workers 4 --out results/manual
Terminal 2:
    python3 worker.py --id 1 --out results/manual
Terminal 3:
    python3 worker.py --id 2 --out results/manual
Terminal 4:
    python3 worker.py --id 3 --out results/manual
Terminal 5:
    python3 worker.py --id 4 --out results/manual
On Windows replace python3 with py -3. No typing or file selection is needed
inside a running worker. Every worker must have a DIFFERENT nonzero ID.
The server waits for all four workers, then processes the task queue.

Optional separate computers: server --host 0.0.0.0; each worker uses
--server SERVER_LAN_IP --port 39061. Use the same --run-id on all processes.
Permit inbound UDP on that port through the server firewall. Manual defaults
are 127.0.0.1, port 39061, run 361001; the automated runner overrides these.
The server stops if the run has not finished in 90 seconds; workers stop by
95 seconds. These are prototype guards, not final impairment-test settings.

4. WHAT THE PROGRAM DOES
Task t hashes numbers (t-1)*200 through t*200-1. Each is encoded as !Q;
SHA-256 returns 32 raw bytes. The server independently verifies every digest.
WORKER_JOIN -> WELCOME -> TASK_DISPATCH -> TASK_RESULT -> ACK_RESULT.
Workers send HEARTBEAT every 500 ms. Server sends STOP at completion.
Unique results are stored once; repeated matching results are acknowledged.
Workers cache answers and resend unacknowledged replies every 300 ms.
Server assignment timeout is 1 s; worker eligibility window is 2 s.
A simple fixed-timer recovery mechanism is included, but only baseline
correctness is validated by the supplied evidence.

5. OUTPUT AND EVIDENCE
The included evidence/baseline folder contains five real Linux UDP loopback runs.
Each run includes:
  server.jsonl, worker_N.jsonl: all sent/received packets, UTC epoch nanoseconds,
    monotonic nanoseconds, endpoints, sizes, IDs, message names and packet hex.
  summary.json: server metrics.
  results.json: accepted task IDs and SHA-256 digests.
  worker_N_summary.json: computations, cache hits and time metrics.
  server_0.txt and worker_*.txt: captured process console output.
Top-level evidence files include measurements.csv and environment_and_summary.json.
Task completion time starts once four workers are registered and ends when the
1000th distinct result is accepted. It excludes startup and shutdown grace.
worker_idle_time_ms is lifetime minus calculation time, including ACK waits
and shutdown grace. reassigned_task_count currently counts every redispatch,
including same-worker redispatch; refine this for the final cross-worker metric.
Observed variation reflects Python/OS scheduling and process-start ordering.
These are not LAN latency estimates and no artificial impairment was applied.

6. TESTS
    python3 -m unittest discover -s tests -v
Tests cover header roundtrip, 512-byte cap, checksum/framing rejection.
The baseline script separately validates all answers and task/execution counts.

7. FILES TO SUBMIT FOR PHASE 1
  docs/Proposal.pdf                 (2 pages, maximum allowed is 3)
  docs/Mini_RFC_Draft.pdf           (sections 1-3, 4 pages)
  protocol.py, compute.py, server.py, worker.py
  run_baseline.py, tests/, README.txt
  evidence/baseline/                (actual logs and CSV measurements)
  Online 5-minute demo LINK inside this README.txt
Editable document text is in docs/*.txt; document generation source and SVG
architecture illustration are also provided. Document regeneration needs
reportlab and Poppler, but running the protocol does not.

8. PHASE 1 / PHASE 2 BOUNDARY
Implemented: binary UDP exchange, registration, heartbeats, unique task IDs,
checksum, result ACK/retry, answer caching, assignment timeouts, duplicate-result
suppression, four-worker baseline automation and packet logging.
Still required for Phase 2: implement/test payload fragmentation, validate worker
crash recovery, 10% netem loss and server-outbound 150 ms delay, capture at least
two real pcaps per scenario, repeat measurements, refine metrics and add graphs.
No pcap or impaired-network measurements are fabricated or included.
The proposed v2 fragmentation format is described in the draft and is NOT
accepted by the current v1 decoder.

9. LIMITATIONS TO EXPLAIN
No authentication or encryption; CRC covers only the body. All results/cache
state is in memory. Dispatcher crashes are not recovered. Run IDs are manually
configured and must be changed between sessions when delayed traffic may exist.
Distinct workers may calculate the same task under reassignment, even though
the server accepts one result. No global exactly-once execution claim is made.
Body lengths and control/task identifiers are validated. Broader adversarial
and authentication tests remain future work.

10. BEFORE SUBMITTING
[ ] Fill all team names/IDs, group and section.
[ ] Team members review and customize design, code and protocol choices.
[ ] Run the baseline on your own Windows/Linux environment and inspect logs.
[ ] Upload the reviewed five-minute demo; test public-link viewing.
[ ] Replace the online-link placeholder in this README.
[ ] Keep a real git repository with ongoing team commits for final submission.
    git init
    git add .
    git commit -m "Phase 1: reviewed Aster Dispatch UDP prototype"
Do not invent past commits or claim this generated snapshot is historical work.
