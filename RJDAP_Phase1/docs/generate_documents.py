from pathlib import Path
import json, struct, zlib, html
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont("Helvetica", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Helvetica-Bold", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Courier", "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"))
pdfmetrics.registerFontFamily("Helvetica", normal="Helvetica", bold="Helvetica-Bold", italic="Helvetica", boldItalic="Helvetica-Bold")

root=Path(__file__).resolve().parents[1]
docs=root/'docs'
summary=json.loads((root/'evidence/baseline/environment_and_summary.json').read_text())
metrics=summary['total_completion_time_seconds']
BLUE=HexColor('#142E49'); TEAL=HexColor('#007E87'); INK=HexColor('#23384B'); GRAY=HexColor('#526576')
style=ParagraphStyle('body',fontName='Helvetica',fontSize=10.5,leading=15,textColor=INK,spaceAfter=8)
small=ParagraphStyle('small',parent=style,fontSize=8.7,leading=12)
class PDF:
 def __init__(self,path,label):
  self.c=canvas.Canvas(str(path),pagesize=(595.28,841.89)); self.label=label; self.page=0; self.y=0
 def new(self,title,kicker):
  if self.page:self.c.showPage()
  self.page+=1; c=self.c
  c.setFillColor(BLUE); c.rect(0,752,596,90,fill=1,stroke=0)
  c.setFillColor(HexColor('#76DCE0'));c.setFont('Helvetica-Bold',9);c.drawString(42,813,kicker.upper())
  c.setFillColor(white);c.setFont('Helvetica-Bold',22);c.drawString(42,779,title)
  c.setStrokeColor(HexColor('#D8E2EA'));c.line(42,43,553,43)
  c.setFillColor(GRAY);c.setFont('Helvetica',8);c.drawString(42,29,self.label+' | CSE361 | Fall 2026');c.drawRightString(553,29,str(self.page))
  self.y=729
 def h(self,text):
  self.y-=9;self.c.setFillColor(TEAL);self.c.setFont('Helvetica-Bold',12);self.c.drawString(42,self.y,text);self.y-=22
 def p(self,text,st=style):
  p=Paragraph(text,st);w,h=p.wrap(511,1000)
  if self.y-h<55:raise ValueError(('page overflow',text[:80],self.y,h))
  p.drawOn(self.c,42,self.y-h);self.y-=h+9
 def table(self,rows,widths):
  data=[[Paragraph(html.escape(str(v)),small) for v in row] for row in rows]
  t=Table(data,colWidths=widths,hAlign='LEFT')
  t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#E4F2F3')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,-1),.4,HexColor('#D8E2EA'))]))
  w,h=t.wrap(511,1000)
  if self.y-h<55:raise ValueError(('table overflow',self.y,h))
  t.drawOn(self.c,42,self.y-h);self.y-=h+12
 def code(self,text):
  for line in text.splitlines():
   self.c.setFillColor(INK);self.c.setFont('Courier',8.5);self.c.drawString(48,self.y-12,line);self.y-=14
  self.y-=10
 def save(self):self.c.save()

p=PDF(docs/'Proposal.pdf','Phase 1 proposal')
p.new('Aster Dispatch','Project 2 / RJDAP / Proposal')
p.p('<b>A stateless task-distribution protocol over UDP</b><br/>Protocol: Aster Dispatch (AD), version 1. Prepared for Phase 1, Week 7.')
p.h('Team details - complete before submission')
p.p('Abdelrahman Emad - 24P0026<br/>Other members and student IDs: [ADD TEAM MEMBERS]<br/>Group / section and team name: [ADD DETAILS]')
p.h('Assigned scenario and motivation')
p.p('We selected Project 2: RJDAP (Distributed Fleet Defense). One dispatcher manages a queue of independent calculation tasks, and four worker programs calculate and return the results. UDP keeps the transport simple, while our application defines registration, task identity, acknowledgments and recovery rules.')
p.p('The goal is to finish every task and accept each result once even if packets are lost or repeated. A network cannot be made loss-free. Instead, the protocol detects missing responses and retries or reassigns work.')
p.h('A small, deterministic application')
p.p('The baseline contains 1,000 tasks. Task t hashes 200 consecutive integers starting at (t - 1) x 200. Each integer is encoded as an unsigned 64-bit big-endian value. The worker returns the 32-byte SHA-256 digest of their concatenation. The dispatcher independently verifies the digest before accepting it.')
p.p('This calculation is deliberately small: the project evaluates the protocol rather than a complex application. All workload data is deterministic; there is no randomized task generation.')
p.h('Proposed approach')
p.table([['Component','Responsibility'],['Dispatcher','Register workers; wait for four; assign one task per available worker; verify and record unique results; acknowledge accepted results.'],['Workers','Join, send heartbeats, compute tasks, cache answers and retransmit unacknowledged results.'],['Shared protocol','24-byte binary header, explicit run/task/worker/attempt IDs, bounded payload and CRC-32.']],[100,411])
p.new('Scope, plan and evidence','Proposal / page 2')
p.h('Phase 1 scope')
p.p('Deliverables: this proposal; Mini-RFC sections 1-3; portable Python server and worker; automated baseline script; timestamped packet logs; README.txt; and a five-minute demo walkthrough. The online viewing link must be added after uploading the video.')
p.p('The prototype already includes periodic heartbeats, fixed timers, result retries, a per-worker answer cache and server result deduplication. These support the design but have only been validated here on the normal loopback baseline. Full fault testing is reserved for Phase 2.')
p.h('Two team-specific design choices')
p.p('<b>Run-scoped completion key:</b> (Run_ID, Task_ID) identifies a completed task, so packets from a different experiment cannot be treated as current results. The implementation uses a configured run ID; later deployments must ensure IDs are not reused with delayed traffic.')
p.p('<b>Retained-answer / attempt split:</b> workers cache computation by Task_ID within a run, but retransmission tracking uses (Task_ID, Attempt_Num). A repeated assignment can reuse the answer without another calculation. Results from expired assignments are ignored unless that task is already completed, in which case matching duplicate results are acknowledged again.')
p.p('These are proposed team-specific combinations of established ideas, not claims of novel research. The team must review, understand and adapt the design to its own decisions before submission.')
p.h('Measured baseline and feasibility')
p.p(f"Five real Linux loopback runs completed 1,000 verified tasks each using four workers. Minimum / median / maximum completion time: <b>{metrics['min']:.4f} / {metrics['median']:.4f} / {metrics['max']:.4f} seconds</b>. Each run recorded exactly 1,000 computations, zero task reassignments and zero duplicate results. These are local prototype measurements, not impaired-network or Windows results.")
p.h('Team work allocation')
p.table([['Owner','Responsibility'],['Member 1','Proposal, team details and coordination'],['Member 2','Wire format, architecture and Mini-RFC'],['Member 3','Dispatcher and result verification'],['Member 4','Worker, heartbeats and answer cache'],['Member 5','Automation, evidence, README and demo upload']],[92,419])
p.p('Phase 2: validate crash recovery, 10% loss and server-outbound 150 ms delay with Linux tc/netem; implement and test payload fragmentation; collect required pcaps and performance metrics. Phase 3: finalize the report, protocol specification, slides, demo and repository history.',small)
p.save()

p=PDF(docs/'Mini_RFC_Draft.pdf','Mini-RFC draft | Aster Dispatch v1')
p.new('1. Introduction','Mini-RFC / sections 1-3')
p.p('<b>Aster Dispatch (AD), version 1</b><br/>Course scenario: Project 2, Reliable Job Dispatch &amp; Aggregation Protocol (RJDAP). Status: Phase 1 draft; baseline prototype implemented.')
p.h('1.1 Purpose and operating assumptions')
p.p('AD distributes stateless calculations from one dispatcher to four or more workers using IPv4 UDP. The dispatcher maintains a continuous queue of at least 1,000 jobs. Workers return deterministic results. The server records each task result at most once and retries unfinished work to aim for eventual completion.')
p.p('Workers and dispatcher are trusted participants on a controlled network. CRC-32 detects accidental payload corruption; it is not authentication. This draft has no encryption, persistence or dispatcher failover. Exactly-once acceptance applies only to the current dispatcher process and run, not across server crashes.')
p.h('1.2 Constraints and current implementation')
p.table([['Constraint','Design decision'],['Transport','Python 3 standard-library UDP sockets only.'],['Packet cap','At most 512 application datagram bytes INCLUDING the 24-byte AD header; body at most 488 bytes.'],['Topology','One server, four workers; server waits for all four joins.'],['Workload','Task t: start=(t-1)*200, count=200; digest SHA-256 over concatenated !Q integer encodings.'],['Timing','Result retry 300 ms; heartbeat 500 ms; join refresh 1 s; assignment timeout 1 s; eligibility requires a packet within 2 s.'],['Evidence','Five measured Linux loopback baselines; no loss/delay/crash acceptance claim.']],[100,411])
p.h('1.3 Design justification and originality')
p.p('AD carries a Run_ID to scope task completion records, and separates a retained answer key from an attempt-specific acknowledgment key. These two design choices make repeated experiments and repeated assignments explicit. They combine known reliability techniques; the team must own and justify its final design.')
p.p('Unlike TCP, AD exposes application task identity and worker assignment. Unlike MQTT-SN, it uses a task queue and result/ack exchange rather than a topic-based publish/subscribe model. It is intentionally a small course protocol rather than a replacement for either standard.')
p.p('Background references: RFC 768 (UDP), RFC 791 (IPv4), and Python documentation for socket, struct, hashlib and zlib. The course project brief is the authority for deliverables.',small)
p.new('2. Protocol Architecture','Mini-RFC / architecture and state')
p.h('2.1 Entities and normal sequence')
p.p('The dispatcher owns pending tasks, current assignments and an in-memory completed-result table. Each worker owns a result cache and unacknowledged-result table. A worker has at most one actively assigned calculation; retained replies may coexist with later assignments.')
p.table([['Step','Worker','Dispatcher'],['1','WORKER_JOIN (INIT)','Register address and reply WELCOME.'],['2','Receive TASK_DISPATCH (DATA)','Wait for four registered workers; assign unique tasks.'],['3','Calculate; send TASK_RESULT','Validate checksum, current assignment and digest.'],['4','Receive ACK_RESULT; clear retry entry','Store once, acknowledge, assign next task.'],['5','Periodic HEARTBEAT','Track recent traffic and task deadlines.'],['6','Receive STOP and exit','After completion, serve duplicate replies for 1.5 s; send STOP three times.']],[40,220,251])
p.h('2.2 Finite-state machines')
p.table([['Entity','Transition and action'],['Dispatcher task','PENDING -> ASSIGNED when sent. ASSIGNED -> COMPLETED on verified matching result. ASSIGNED -> PENDING after the 1 s timeout. COMPLETED + matching duplicate -> COMPLETED, re-ACK and increment duplicate counter.'],['Worker','JOINING -> READY on server response. READY -> COMPUTING on task. COMPUTING -> WAIT_ACK after reply. WAIT_ACK -> READY on ACK. WAIT_ACK + 300 ms timeout -> resend cached reply. A new task may arrive before an earlier ACK; each ACK is matched independently.'],['Worker cache','Task first seen -> compute and retain digest. Same task and payload -> reuse digest. Same task with different payload -> reject. STOP -> exit; fail run if unacknowledged replies remain.']],[100,411])
p.p('The accompanying Architecture.svg illustrates the four-worker topology and dispatcher task-state transitions.',small)
p.h('2.3 Timeouts and acceptance semantics')
p.p('Phase 1 uses fixed RTO_task = 1.0 s and RTO_result = 0.3 s. The server may reassign an expired task to any eligible idle worker, including the same worker. The reported reassigned_task_count counts all redispatches; the final Phase 2 metric must separately count moves to a different worker.')
p.p('A delayed worker may compute a task also assigned elsewhere. AD guarantees one accepted result per task during a run, not globally one physical computation under failures. Baseline instrumentation separately checks that every task was computed exactly once.')
p.new('3. Message Formats','Mini-RFC / binary header')
p.h('3.1 Header layout - 24 bytes')
p.p('All multi-byte integers use network byte order (big-endian). Python packing format: <b>!2sBBIIIHHI</b>. Offsets are zero-based. Bit ranges refer to the complete header, with bit 0 at the start of the datagram.')
p.table([['Field','Bytes / bits','Offset','Meaning'],['Protocol_ID','2 / 16','0-1','ASCII AD (hex 41 44).'],['Version','1 / 8','2','1. Unsupported versions are rejected.'],['Message_Type','1 / 8','3','1..7 as defined on the next page.'],['Run_ID','4 / 32','4-7','Experiment identifier; reject other runs.'],['Task_ID','4 / 32','8-11','1..1000 for baseline; zero for control.'],['Worker_ID','4 / 32','12-15','Nonzero worker identity.'],['Attempt_Num','2 / 16','16-17','Starts at 1 per task; increments on redispatch.'],['Payload_Length','2 / 16','18-19','Body length in bytes, 0..488.'],['Payload_Checksum','4 / 32','20-23','zlib.crc32(body), unsigned. Empty body: zero.']],[112,72,50,277])
p.p('Exact bit ranges in field order: 0-15, 16-23, 24-31, 32-63, 64-95, 96-127, 128-143, 144-159, 160-191. Total: 192 bits.',small)
p.h('3.2 Validation and identity')
p.p('Before processing a packet, check total size, protocol ID, version, message type, exact body length, control/task identifiers and CRC-32. Log every received datagram, including rejected ones. Check Run_ID and source address; a registered worker ID remains bound to its observed UDP address. Each worker checks the dispatcher address and its own Worker_ID.')
p.p('Task completion key: (Run_ID, Task_ID). Assignment match: (Task_ID, Worker_ID, Attempt_Num). Worker reply-retry key: (Task_ID, Attempt_Num), within a single configured run. CRC covers the payload only; it does not protect the header from deliberate tampering.')
p.h('3.3 Executable sample')
body=struct.pack('!II',0,200)
packet=struct.pack('!2sBBIIIHHI',b'AD',1,3,361001,1,1,1,len(body),zlib.crc32(body))+body
p.p('Example: dispatch Task 1 to Worker 1, Run_ID 361001, attempt 1. Body means start=0 and count=200. Total datagram: 32 bytes.')
p.code(' '.join(f'{b:02x}' for b in packet[:16])+'\n'+' '.join(f'{b:02x}' for b in packet[16:]))
p.new('3. Message Formats (continued)','Mini-RFC / bodies and evolution')
p.h('3.4 Message types and payloads')
p.table([['Value / type','Body','Use'],['1 WORKER_JOIN','Empty','Worker registration and periodic refresh (INIT).'],['2 HEARTBEAT','Empty','Liveness indication; Task_ID and attempt zero.'],['3 TASK_DISPATCH','!II: start, count (8 bytes)','Calculation request (DATA); nonzero task and attempt.'],['4 TASK_RESULT','32 raw digest bytes','SHA-256 answer; echo task and attempt.'],['5 ACK_RESULT','Empty','Echo acknowledged task, worker and attempt.'],['6 WELCOME','Empty','Registration response; control IDs zero.'],['7 STOP','Empty','Run completed; control IDs zero.']],[133,160,218])
p.p('All message types carry the same Run_ID and intended Worker_ID. Control messages use Task_ID=0 and Attempt_Num=0. For RESULT/ACK the task and attempt are echoed unchanged. Dispatch and result packets are 32 and 56 bytes respectively.')
p.h('3.5 Fragmentation rules - proposed Phase 2 extension')
p.p('Current tasks fit in 8 bytes and results in 32 bytes, so the Phase 1 implementation accepts only unfragmented task bodies. The Project 2 brief also requires payload fragmentation; it remains an explicit Phase 2 item, not an implemented feature.')
p.p('Proposed v2: retain the v1 base header with Version=2 and add Fragment_Index:uint16, Fragment_Count:uint16, Total_Length:uint32 after it. The extended header is 32 bytes, leaving 480 body bytes under the 512-byte cap. CRC remains per-fragment; Payload_Length describes the fragment body only.')
p.p('Reassemble by (Run_ID, Task_ID, Worker_ID, Attempt_Num, Message_Type); index is zero-based. Require consistent count/total length, cap total data at 65,536 bytes, ignore duplicate fragment indexes, accept out-of-order fragments, and discard incomplete assemblies after the task timeout. Retry the whole message for a simple first implementation. No fragment is executed until the complete body validates.')
p.h('3.6 Phase 1 boundary and next checks')
p.p('Still to validate or extend: 10% loss, 150 ms server-outbound delay, hard worker crash, fragmentation, packet captures and a real Windows run. Run IDs are configured manually and completion/cache tables are volatile. The baseline runner checks all 1,000 digests and records actual computation counts, timings and packet logs.')
p.p('The final report must define worker idle time precisely. Current worker_idle_time_ms is process lifetime minus hash-computation time, including registration, ACK waiting and shutdown grace; it is not a pure queue-wait metric.',small)
p.save()

# Preserve editable sources: PDF text extraction retains complete text and tables.
import subprocess
for name in ('Proposal','Mini_RFC_Draft'):
 subprocess.run(['pdftotext','-layout',str(docs/(name+'.pdf')),str(docs/(name+'.txt'))],check=True)
print('Created proposal (2 pages) and Mini-RFC (4 pages).')
