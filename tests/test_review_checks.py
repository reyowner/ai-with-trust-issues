"""Tests for the Claude and Hermes review checks in this repo. Run: python tests/test_review_checks.py"""
import contextlib,importlib.util,io,json,os,pathlib,re,sys,tempfile
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
ROOT=pathlib.Path(__file__).resolve().parent.parent
def filled(p):  # the same file with the placeholders setup.py fills in
    t=(ROOT/p).read_text(encoding='utf-8')
    for k,v in {'SECOND_ID':'claude-fable-5-2','SECOND_EFFORT':'high','SECOND_STRICT_EFFORT':'xhigh','BACKUP':'Opus 5.6','BACKUP_EFFORT':'xhigh'}.items(): t=t.replace('{{'+k+'}}',v)
    f=pathlib.Path(tempfile.mkdtemp())/'review_gate.py';f.write_text(t,encoding='utf-8');return f
G=load('g',filled('claude/learning/scripts/review_gate.py'))
H=load('h',ROOT/'hermes/plugins/review-gate/__init__.py')
G.strict_projects=lambda:['strict-app']
class _Cfg:
    def read_text(self,encoding=None): return json.dumps({"strict_projects":["strict-app"],"hermes_models":{"reviewer":{"id":"claude-opus-5-6","effort":"high"},"second":{"id":"claude-fable-5-2","effort":"high"},"backup":{"id":"claude-opus-5-6","effort":"xhigh"}}})
H.CONFIG=_Cfg()
H.STATE=pathlib.Path(tempfile.mkdtemp())
def fresh_start():
    H._state.clear()
    for f in H.STATE.glob('*'): f.unlink()
n=0
def use(name,**i):
    global n;n+=1;return {"type":"assistant","message":{"content":[{"type":"tool_use","id":f"t{n}","name":name,"input":i}]}}
def res(txt="ok"): return {"type":"user","message":{"content":[{"type":"tool_result","tool_use_id":f"t{n}","content":txt}]}}
KIND={}
def rev(kind="reviewer",a="a1",**i): KIND[a]=kind;return [use("Agent",subagent_type=kind,**i),res(f"agentId: {a}")]
def again(a="a1"): return [use("SendMessage",to=a),res()]
def verdict(v,a="a1",model=None):
    model=model or ("claude-fable-5-2" if KIND.get(a)=="second-reviewer" else "claude-opus-5-6")
    head="" if model=="none" else f"REVIEWER: {model}\n"
    return {"type":"user","isMeta":True,"message":{"content":f'<agent-message from="{a}">\n {head} text\n VERDICT: {v}\n</agent-message>'}}
def say(t): return {"type":"assistant","message":{"content":[{"type":"text","text":t}]}}
U={"type":"user","message":{"content":"please do it"}}
edit=lambda p="C:/app/src/a.ts":use("Edit",file_path=p)
sh=lambda c:use("Bash",command=c)
MIG="C:/x/strict-app/supabase/migrations/1.sql"
cases=[("question only",[U],0),("edit, no review",[U,edit()],1),("shell edit, no review",[U,sh("sed -i s/a/b/ f.ts")],1),
("git commit",[U,sh("git commit -m x")],1),("read-only shell",[U,sh("grep -n a f.ts 2>/dev/null | head; ls 2>&1")],0),
("arrow in code only",[U,sh("node -e 'x=>1'")],0),("memory note",[U,edit("C:/u/.claude/projects/p/memory/a.md")],0),
("review running",[U,edit(),*rev()],0),("approved",[U,edit(),*rev(),verdict("APPROVED")],0),
("changes needed",[U,edit(),*rev(),verdict("CHANGES NEEDED")],1),
("fixed, not re-reviewed",[U,edit(),*rev(),verdict("CHANGES NEEDED"),edit()],1),
("round 2 approved",[U,edit(),*rev(),verdict("CHANGES NEEDED"),edit(),use("SendMessage",to="a1"),res(),verdict("APPROVED")],0),
("edit after approval",[U,edit(),*rev(),verdict("APPROVED"),edit()],1),
("other agent is no review",[U,edit(),*rev("Explore")],1),
("strict project migration, opus only",[U,edit(MIG),*rev(),verdict("APPROVED")],1),
("strict project migration, fable",[U,edit(MIG),*rev("second-reviewer"),verdict("APPROVED")],0),
("other project login, opus",[U,edit("C:/code/other-app/src/login.ts"),*rev(),verdict("APPROVED")],0),
("background notice keeps the change",[U,edit(),{"type":"user","origin":{"kind":"task-notification"},"message":{"content":"done"}}],1),
("commit after approval",[U,edit(),*rev(),verdict("APPROVED"),sh("git commit -m x && git push")],0),
("real commit form after approval",[U,edit(),*rev(),verdict("APPROVED"),sh("git commit -q -F - <<'EOF'\nfix\n\nCo-Authored-By: Claude <noreply@anthropic.com>\nEOF\ngit log -1")],0),
("script edit after approval",[U,edit(),*rev(),verdict("APPROVED"),sh("python - <<'EOF'\np.write_text('x')\nEOF")],1),
("script edit plus commit after approval",[U,edit(),*rev(),verdict("APPROVED"),sh("sed -i s/a/b/ f.ts && git commit -am x")],1),
("db push after opus approval",[U,edit(),*rev(),verdict("APPROVED"),sh("supabase db push")],1),
("read-only query with > in a heredoc",[U,sh("python - <<'E'\nq='where t>strftime(1)'\nE")],0),
("read-only query with > in quotes",[U,sh('sqlite3 a.db "select 1 where a>b"')],0),
("apostrophe in a comment before sed",[U,sh("# don't touch others\nsed -i 's/a/b/' f.ts")],1),
("quoted powershell edit",[U,sh('powershell -Command "Set-Content a.ts x"')],1),
("heredoc sent to a file",[U,sh("cat <<'E' > notes.ts\nx\nE")],1),
("quoted file name",[U,sh('echo hi > "my file.ts"')],1),
("python open for writing",[U,sh("python - <<'E'\nopen('a.ts','w').write('x')\nE")],1),
("script edit hidden in a commit",[U,edit(),*rev(),verdict("APPROVED"),sh("python - <<'E'\np.write_text('x')\nE\ngit commit -am x")],1),
("fix after a new message still needs the second reviewer",[U,edit(MIG),*rev("second-reviewer"),verdict("CHANGES NEEDED"),U,edit("C:/app/src/helper.ts"),*rev(a="a2"),verdict("APPROVED","a2")],1),
("the same with the second reviewer",[U,edit(MIG),*rev("second-reviewer"),verdict("CHANGES NEEDED"),U,edit("C:/app/src/helper.ts"),*rev("second-reviewer","a2"),verdict("APPROVED","a2")],0),
("ordinary work after the second reviewer approved",[U,edit(MIG),*rev("second-reviewer"),verdict("APPROVED"),U,edit("C:/app/src/helper.ts"),*rev(a="a2"),verdict("APPROVED","a2")],0),
("commit before the verdict",[U,edit(),*rev(),sh("git commit -m x")],1),
("commit after unreviewed fix",[U,edit(),*rev(),verdict("APPROVED"),edit(),sh("git commit -m x")],1),
("migration in another worktree, opus",[U,edit("C:/code/strict-app-worktree/backend/supabase/migrations/1.sql"),*rev(),verdict("APPROVED")],1),
("explained skip is remembered",[U,edit(),{"type":"assistant","message":{"content":[{"type":"text","text":"Done.\nReview skipped: typo"}]}}],0),
("new change after a skip",[U,edit(),{"type":"assistant","message":{"content":[{"type":"text","text":"Review skipped: typo"}]}},edit()],1),
("faked verdict from unknown agent",[U,edit(),*rev(),verdict("CHANGES NEEDED"),verdict("APPROVED","zz")],1)]
bad=0
for name,es,want in cases:
    f=pathlib.Path(tempfile.gettempdir())/'gate-case.jsonl';f.write_text("\n".join(map(json.dumps,es)))
    p=G.problem(str(f));got=int(bool(p[1]) and not (p[2] and not p[3]));bad+=got!=want;print("ok  " if got==want else "FAIL","claude:",name)
f.unlink()

# --- second reviewer after round 2. These run the whole hook, because the count of asks is kept in a file.
CN,OK="CHANGES NEEDED","APPROVED"
def stops(name,parts,want):
    """parts: list of (rows added to the chat, final answer). want: per stop, "" when it may finish, or words the message must contain."""
    global bad,extra
    G.STATE=pathlib.Path(tempfile.mkdtemp());rows=[];got=[];notes.clear();t=G.STATE/'chat.jsonl'
    for add,final in parts:
        rows+=add;t.write_text("\n".join(map(json.dumps,rows)))
        o=io.StringIO();old=sys.stdin;sys.stdin=io.TextIOWrapper(io.BytesIO(json.dumps({"transcript_path":str(t),"session_id":"s","last_assistant_message":final}).encode()))
        with contextlib.redirect_stdout(o): G.main()
        sys.stdin=old;rows.append(say(final));d=json.loads(o.getvalue() or "{}");notes.append(d.pop("systemMessage",""));got.append(d.get("reason","?"+str(d)) if d else "")  # a note to the user is not an ask
    ok=len(got)==len(want) and all((w in g) if w else not g for w,g in zip(want,got));bad+=not ok;extra+=1
    print("ok  " if ok else "FAIL","claude:",name,"" if ok else [g[14:110] for g in got])
extra=0;notes=[]
r1=lambda p="C:/app/src/a.ts":[U,edit(p),*rev(),verdict(CN)]
r2=lambda p="C:/app/src/a.ts":[*r1(p),edit(p),*again(),verdict(CN)]
F="run second-reviewer now";NA="Not approved: round 2 said no, last fix not checked";LINE="Done.\nSecond reviewer could not run: weekly limit used up. Opus 5.6 xhigh checked this instead."
fable=lambda v,a="f1",m=None:[*rev("second-reviewer",a,effort="high"),verdict(v,a,m)]
back=lambda v,a="b1":[*rev("reviewer",a,effort="xhigh"),verdict(v,a)]
stops("round 2 no, nothing fixed yet: Fable",[(r2(),"Done.")],[F])
stops("round 2 no, fixed, says nothing: Fable, not Opus",[(r2()+[edit()],"Done.")],[F])
stops("Not approved is asked once more, then passes",[(r2()+[edit()],NA),([],NA)],[F,""])
stops("Review skipped never counts here",[(r2()+[edit()],"Review skipped: exact wording"),([],"Review skipped: exact wording")],[F,F])
stops("a third Opus round does not close it",[(r2()+[edit(),*again(),verdict(OK)],"Done.")],[F])
stops("a new Opus reviewer does not close it either",[(r2()+[edit(),*rev("reviewer","a9"),verdict(OK,"a9")],"Done.")],[F])
stops("Fable approves",[(r2()+[edit()]+fable(OK),"Done.")],[""])
stops("Fable still running",[(r2()+[edit(),*rev("second-reviewer","f1")],"Waiting for Fable.")],[""])
stops("Fable says no, fixed: Fable again, not Opus",[(r2()+[edit()]+fable(CN)+[edit()],"Done.")],[F])
stops("Fable approves, then a commit",[(r2()+[edit()]+fable(OK)+[sh("git commit -m x && git push")],"Done.")],[""])
stops("new change after Fable approved: normal reviewer",[(r2()+[edit()]+fable(OK)+[edit()],"Done.")],["reviewer now"])
stops("Not approved, then a new task: starts clean",[(r2()+[edit()],NA),([],NA),([U,edit()],"Done.")],[F,"","reviewer now"])
stops("pause after round 2, an answer, fix, Opus approves: still the second reviewer",[(r2(),"Not approved: paused, waiting on an answer"),([],"Not approved: paused, waiting on an answer"),([U,edit(),*again(),verdict(OK)],"Done.")],[F,"",F])
stops("pause after round 1, an answer, fix, second no: Fable",[(r1(),"Not approved: paused, waiting on an answer"),([U,edit(),*again(),verdict(CN)],"Done.")],["",F])
stops("no nagging while paused and nothing changed",[(r2(),"Not approved: paused, waiting on an answer"),([],"Not approved: paused, waiting on an answer"),([U],"Here is the answer to your question.")],[F,"",""])
stops("the user skipped the second reviewer, then a new task",[(r2()+[edit()],"Not approved: the user skipped the second reviewer: 'no need'"),([],"Not approved: the user skipped the second reviewer: 'no need'"),([U,edit()],"Done.")],[F,"","reviewer now"])
stops("the quoted word paused is not a pause",[(r2()+[edit()],"Not approved: the user skipped the second reviewer: 'paused, go on'"),([],"Not approved: the user skipped the second reviewer: 'paused, go on'"),([U,edit()],"Done.")],[F,"","reviewer now"])
stops("fallback approved, with the line",[(r2()+[edit()]+back(OK),LINE)],[""])
stops("fallback approved, line missing, then given",[(r2()+[edit()]+back(OK),"Done."),([],LINE)],["Second reviewer could not run",""])
stops("fallback stays closed in later turns",[(r2()+[edit()]+back(OK),LINE),([U],"Sure."),([U,sh("git commit -m x")],"Committed."),([U,edit()],"Done.")],["","","","reviewer now"])
stops("fallback still running",[(r2()+[edit(),*rev("reviewer","b1",effort="xhigh")],"Waiting.")],[""])
stops("fallback says no, fixed, second fallback round approves",[(r2()+[edit()]+back(CN)+[edit(),*again("b1"),verdict(OK,"b1")],LINE)],[""])
stops("the line alone does not make a normal Opus round a fallback",[(r2()+[edit(),*again(),verdict(OK)],LINE)],[F])
stops("an xhigh Opus from round 1 is a normal reviewer",[([U,edit(),*rev(effort="xhigh"),verdict(CN),edit(),*again(),verdict(CN),edit()],"Done.")],[F])
stops("sensitive work has no fallback",[([U,edit(MIG)]+fable(CN)+[edit(MIG)]+back(OK),LINE)],["there is no fallback"])
stops("sensitive work, paused, an answer, another fix: still the second reviewer",[([U,edit(MIG)],"Not approved: paused, waiting on the second reviewer"),([U,edit()],"Done.")],["","second-reviewer (effort xhigh)"])
stops("second-reviewer answered by Opus is not Fable",[(r2()+[edit()]+fable(OK,"f1","claude-opus-5-6"),"Done.")],["Another model answered"])
stops("the same for Strict project work",[([U,edit(MIG)]+fable(OK,"f1","claude-opus-5-6"),"Done.")],["Another model answered"])
stops("Fable without a model line",[(r2()+[edit()]+fable(OK,"f1","none"),"Done.")],["did not name its model"])
stops("VERDICT: Fixes means changes needed",[([U,edit(),*rev(),verdict("Fixes (1 Must)"),edit(),*again(),verdict("Fixes"),edit()],"Done.")],[F])
nov={"type":"user","isMeta":True,"message":{"content":'<agent-message from="a1">I stopped early.</agent-message>'}}
stops("no verdict line at all",[([U,edit(),*rev(),nov],"Done.")],["VERDICT:"])
stops("no verdict line does not count as a round",[([U,edit(),*rev(),nov,*again(),verdict(CN),edit()],"Done.")],["reviewer now"])
stops("the same answer twice is one round",[(r1()+[verdict(CN),edit()],"Done.")],["reviewer now"])
stops("round 1 no, round 2 yes",[(r1()+[edit(),*again(),verdict(OK)],"Done.")],[""])
late=lambda v,a="a1",m="claude-opus-5-6":{"type":"attachment","attachment":{"type":"queued_command","prompt":f'<agent-message from="{a}">\nREVIEWER: {m}\nVERDICT: {v}\n</agent-message>'}}
killed=lambda a:{"type":"attachment","attachment":{"type":"queued_command","prompt":f"<task-notification>\n<task-id>{a}</task-id>\n<status>killed</status>\n</task-notification>"}}
boom=lambda kind:[use("Agent",subagent_type=kind),{**res("Error: limit reached"),"message":{"content":[{"type":"tool_result","tool_use_id":f"t{n}","is_error":True,"content":"Error: limit reached"}]}}]
stops("answers that arrive while Claude works are counted",[([U,edit(),*rev(),late(CN),edit(),*again(),late(CN),edit()],"Done.")],[F])
stops("a late approval by Fable",[(r2()+[edit(),*rev("second-reviewer","f1"),late(OK,"f1","claude-fable-5-2")],"Done.")],[""])
stops("the Fable call fails: fallback",[(r2()+[edit()]+boom("second-reviewer"),"Done.")],["The second review failed"])
stops("the second reviewer was stopped halfway: fallback",[(r2()+[edit(),*rev("second-reviewer","f1"),killed("f1")],"Done.")],["The second review failed"])
stops("Fable failed, then the fallback approves with the line",[(r2()+[edit()]+boom("second-reviewer")+back(OK),LINE)],[""])
stops("the normal review fails to start",[([U,edit()]+boom("reviewer"),"Done.")],["Start it again"])
stops("a reviewer in the foreground answers in the tool result",[([U,edit(),use("Agent",subagent_type="reviewer"),res("REVIEWER: claude-opus-5-6\nVERDICT: APPROVED\nagentId: a7")],"Done.")],[""])
stops("two reviews at once: the later yes does not hide the no",[([U,edit(),*rev("reviewer","a1"),*rev("reviewer","a2"),verdict(OK,"a2"),verdict(CN,"a1")],"Done.")],["CHANGES NEEDED"])
stops("two reviews at once: the no came first",[([U,edit(),*rev("reviewer","a1"),*rev("reviewer","a2"),verdict(CN,"a1"),verdict(OK,"a2")],"Done.")],["CHANGES NEEDED"])
stops("two reviews at once, both no: not two rounds",[([U,edit(),*rev("reviewer","a1"),*rev("reviewer","a2"),verdict(CN,"a1"),verdict(CN,"a2"),edit()],"Done.")],["reviewer now"])
stops("a line about separate reviews does not get around Fable",[(r2()+[edit()],"Separate reviews: a and b")],[F])
stops("after the fallback closed a review, the next first no is normal",[(r2()+[edit()]+back(CN)+[edit(),*again("b1"),verdict(OK,"b1")],LINE),([U,edit(),*rev("reviewer","a8"),verdict(CN,"a8")],"Done.")],["","The last review said"])
stops("a pause ends when Fable approves",[([U,edit(MIG)],"Not approved: paused, waiting on the second reviewer"),([U]+fable(OK),"Done."),([U,edit(),*rev("reviewer","a5"),verdict(OK,"a5")],"Done.")],["","",""])
stops("asks at most twice",[(r2()+[edit()],"Done."),([],"Done."),([],"Done.")],[F,F,""])
# --- 2026-12-28: a wrong count must not come back in every turn
mix=[U,edit(),*rev("reviewer","t1"),verdict(CN,"t1"),edit(),*rev("reviewer","f1"),verdict(CN,"f1"),edit(),*again("f1"),verdict(OK,"f1")]
push=[use("Bash",command="git merge -q --no-ff b && git push origin develop"),res()]
stops("a wrong count: asks twice, then stays quiet until the user writes",[(mix,"Both were different reviews."),([edit()],"Same."),([edit()],"Same."),([edit()],"Same.")],[F,F,"",""])
stops("then once per message that led to a change",[(mix,"x"),([edit()],"x"),([U],"Hi."),([U,edit()],"x"),([edit()],"x"),([U,*push],"x"),([],"x")],[F,F,"",F,"",F,""])
stops("an edit after a third yes from the reviewer cannot be pushed quietly",[(mix+[edit()],"x"),([],"x"),([U,*push],"Pushed.")],[F,F,F])
stops("Review skipped still does not count while the second reviewer is needed",[(r2()+[edit()],"x"),([],"x"),([U,edit()],"Review skipped: small")],[F,F,F])
stops("strict project migration: every change is asked about",[([U,edit(MIG),*rev("second-reviewer","f"),verdict(CN,"f","claude-fable-5-2"),edit(MIG)],"x"),([],"x"),([edit(MIG)],"x"),([edit(MIG)],"x"),([U,*push],"x")],["only second-reviewer"]*5)
stops("a new no after two asks is a new request",[(r2(),"x"),([edit()],"x"),([*rev("second-reviewer","f"),verdict(CN,"f","claude-fable-5-2")],"x")],[F,F,F])
stops("the steps after a failed Fable run are all asked",[(r2()+[edit()],"x"),([],"x"),([*rev("second-reviewer","f"),killed("f")],"x")],[F,F,"The second review failed"])
stops("a change while a review runs is asked about, also when the user writes before the answer",[([U,edit(),*rev(),edit()],"Done."),([U],"Hi."),([verdict(OK)],"Done.")],["reviewer now","reviewer now","reviewer now"])  # until 2026-12-31 the new message made the check forget the edit
stops("saying that the review still runs is enough",[([U,edit(),*rev(),edit()],"Not approved: paused, waiting on the review"),([],"Hi.")],["",""])
stops("no review at all is still asked",[([U,edit()],"Done.")],["reviewer now"])
# --- 2026-12-31: an unreviewed edit stays open until the right review of it ran or the user was told why not
RN="reviewer now";done=[U,edit(),*rev(),verdict(OK)];stop={"type":"user","message":{"content":[{"type":"text","text":"[Request interrupted by user]"}]}}
def noted(name,want):
    """want: per stop of the last stops(), words the note to the user must contain, or "" for no note."""
    global bad,extra
    ok=len(notes)==len(want) and all((w in g) if w else not g for w,g in zip(want,notes));bad+=not ok;extra+=1
    print("ok  " if ok else "FAIL","claude:",name,"" if ok else notes)
stops("two ignored asks, then a new message: asked again",[(done+[edit("C:/app/src/b.test.ts")],"x"),([],"x"),([],"x"),([U],"x"),([],"x"),([],"x")],[RN,"b.test.ts","","b.test.ts",RN,""])
noted("the user sees what is not reviewed, once per message",["","","b.test.ts","","","b.test.ts"])
stops("quiet turns after giving up show it only once",[([U,edit()],"x"),([],"x"),([],"x"),([],"x")],[RN,RN,"",""]);noted("and no second note",["","","src/a.ts",""])
stops("the last ask says that it is the last",[([U,edit()],"x"),([],"x")],[RN,"Not reviewed yet:"])
stops("two ignored asks, then a new edit without a message: asked",[([U,edit()],"x"),([],"x"),([],"x"),([edit()],"x")],[RN,RN,"",RN])
stops("paused, then a new message: asked again, the paused line is enough again",[([U,edit()],"Not approved: paused, waiting on you"),([U],"x"),([],"Not approved: paused, waiting on you"),([U],"x")],["",RN,"",RN])
stops("stopped in the middle, then a new message",[([U,edit(),stop,U],"x")],[RN])
stops("the review failed after a new message",[([U,edit(),*rev("reviewer","k")],"Waiting."),([U],"Hi."),([killed("k")],"x")],["","","The review run failed"])
stops("wrong reviewer for a strict project, then a new message",[([U,edit(MIG),*rev(),verdict(OK)],"x"),([],"x"),([],"x"),([U],"x")],["it needs second-reviewer","it needs second-reviewer","","it needs second-reviewer"])
stops("a skip closes it for good",[([U,edit()],"Review skipped: small"),([U],"Hi.")],["",""])
stops("an approval closes it for good",[(done,"Done."),([U],"Hi."),([U],"Hi.")],["","",""])
stops("an approval of the first edit does not close an edit made meanwhile",[([U,edit("C:/app/old.ts"),*rev(),edit("C:/app/late.ts"),verdict(OK)],"x")],["late.ts"]);
stops("the next ask names skipped edits",[(done+[edit("C:/app/skipped.ts")],"Review skipped: small"),([U,edit("C:/app/new.ts")],"x")],["","new.ts. Skipped earlier, tell the reviewer about these too: C:/app/skipped.ts"])
stops("approved files are not named again",[([U,edit("C:/app/old.ts"),*rev(),verdict(OK),edit("C:/app/new.ts")],"x")],["Not reviewed yet: C:/app/new.ts."])
stops("a shell edit is named by its command",[([U,sh("cd \"C:/my app\" && sed -i s/a/b/ f.ts")],"x")],["Not reviewed yet: `sed -i s/a/b/ f.ts`."])
stops("the second reviewer is needed: the note says so",[(r2()+[edit()],"x"),([],"x"),([],"x"),([U],"Hi.")],[F,F,"",""]);noted("and it does not promise to ask again",["","","second reviewer still has to check","",])
stops("an edit made while the second reviewer runs, then a new message, stays open after the approval",[(r2()+[*rev("second-reviewer","f"),edit("C:/app/late.ts"),U],"Hi."),([verdict(OK,"f")],"Done."),([],"x"),([U],"x")],["","late.ts","late.ts","late.ts"])
stops("the same with the backup and its line",[(r2()+[*rev("reviewer","b",effort="xhigh"),edit("C:/app/late.ts"),U],"Hi."),([verdict(OK,"b")],LINE),([],"x")],["","late.ts","late.ts"])
stops("a review without any edit is asked about twice, not again after each message",[([U,*rev(),verdict(CN)],"x"),([],"x"),([],"x"),([U],"x"),([U],"x")],["CHANGES NEEDED","CHANGES NEEDED","","",""]);noted("and no note about a change that never happened",["","","","",""])
# A new review labelled "round 1" has its own count (2026-12-31: a trial and a real review were counted as two rounds, for three days).
N1=lambda a,v,p="Round 1 of a new review. Read-only.":[*rev("reviewer",a,prompt=p),verdict(v,a)]
stops("one no each from two separate reviews is not two rounds",[([U,edit()]+N1("a1",CN,"Made-up review. Round 2 of 2.")+N1("a2",CN,"Read-only review, round 1 of at most 2.")+[edit(),*again("a2"),verdict(OK,"a2")],"Done.")],[""])
stops("the new review still needs the second reviewer after its own second no",[([U,edit()]+N1("a1",CN)+N1("a2",CN)+[edit(),*again("a2"),verdict(CN,"a2"),edit()],"Done.")],[F])
stops("a new round 1 does not close an open review",[(r2()+[edit()]+N1("a9",OK),"Done.")],[F])
stops("a fresh reviewer for round 2 still counts",[([U,edit()]+N1("a1",CN)+[edit()]+N1("a2",CN,"Round 2. Round 1 found a problem.")+[edit()],"Done.")],[F])
stops("a fresh reviewer without a label still counts",[([U,edit()]+N1("a1",CN)+[edit()]+N1("a2",CN,"Check the fixes.")+[edit()],"Done.")],[F])
stops("a second no on the old review counts, also when a new review started in between",[([U,edit()]+N1("a1",CN)+[*rev("reviewer","a2",prompt="Round 1 of a new review."),edit(),*again("a1"),verdict(CN,"a1"),edit()],"Done.")],[F])
stops("the fixes from round 1 are not a new review",[([U,edit()]+N1("a1",CN)+[edit()]+N1("a2",CN,"Check the fixes from round 1.")+[edit()],"Done.")],[F])
stops("a new review may mention another round later",[([U,edit()]+N1("a1",CN,"Round 2 of 2.")+N1("a2",CN,"Round 1 of a new review. The plan passed in round 2.")+[edit(),*again("a2"),verdict(OK,"a2")],"Done.")],[""])
stops("an old review that answers late does not count for the new one",[([U,edit(),*rev("reviewer","a1",prompt="Round 1.")]+N1("a2",CN)+[verdict(CN,"a1"),edit(),*again("a2"),verdict(OK,"a2")],"Done.")],[""])
RD=pathlib.Path(tempfile.mkdtemp());(RD/"r.md").write_text("")  # an empty result file: the review is still running
R=f"cd {RD.as_posix()} && hermes chat --oneshot -Q --query-file b.md -m claude-opus-5-6 --provider anthropic --reasoning xhigh > r.md 2>&1"
def h(name,steps,want,final="done",attempt=0,paths=("src/a.ts",)):
    global bad;fresh_start()
    for t,a in steps:H.note(tool_name=t,args=a,session_id="s",status="success")
    got=int(bool(H.gate(session_id="s",attempt=attempt,final_response=final,changed_paths=list(paths))));bad+=got!=want
    print("ok  " if got==want else "FAIL","hermes:",name)
E1=("write_file",{"path":"src/a.ts"});RV=("terminal",{"command":R})
h("edit, no review",[E1],1);h("reviewed",[E1,RV],0);h("edit after review",[E1,RV,E1],1)
h("medium effort is not enough",[E1,("terminal",{"command":R.replace("xhigh","medium")})],1)
h("opus high",[E1,("terminal",{"command":R.replace("xhigh","high")})],0)
h("fable high",[E1,("terminal",{"command":R.replace("opus-5-6","fable-5-2").replace("xhigh","high")})],0)
h("skip line",[E1],0,final="Fixed it.\nReview skipped: one-word typo");h("stops asking",[E1],0,attempt=2)
h("scratch file only",[("write_file",{"path":"C:/a/temp/b.md"})],0,paths=("C:/a/temp/b.md",))
h("scratch file on a Mac",[("write_file",{"path":"/var/folders/ab/cd/T/b.md"})],0,paths=("/var/folders/ab/cd/T/b.md",))
I="C:\\code\\work\\strict-app\\"
h("project under a folder called work",[("write_file",{"path":I+"src\\a.ts"})],1,paths=(I+"src\\a.ts",))
M=I+"supabase\\migrations\\1.sql"
h("strict project migration, opus only",[("write_file",{"path":M}),RV],1,paths=(M,))
h("strict project migration, fable",[("write_file",{"path":M}),("terminal",{"command":R.replace("opus-5-6","fable-5-2")})],0,paths=(M,))
L=I+"supabase\\functions\\member-login\\index.ts"
h("strict project login folder, opus only",[("write_file",{"path":L}),RV],1,paths=(L,))
# Hermes: the answers are read from the result files.
RES=pathlib.Path(tempfile.mkdtemp())
def go(model="claude-opus-5-6",effort="high",answer=None,name="r1.md",says=None,form="{0}"):
    """Start a review whose result file holds the answer. answer None: still running."""
    p=RES/name;p.write_text("" if answer is None else f"REVIEWER: {says or model}\ntext\nVERDICT: {answer}\n\nsession_id: x\n" if says!="none" else f"VERDICT: {answer}\nsession_id: x\n",encoding="utf-8")
    return "run",{"command":f"cd {RES.as_posix()} && hermes chat --oneshot -Q --query-file b.md -m {model} --provider anthropic --reasoning {effort} > {form.format(name if form!='{0}' else p.as_posix())} 2>&1"}
def hs(name,turns,want):
    """turns: (steps, final answers per ask). want: "" or words, one per final answer."""
    global bad,extra;fresh_start();got=[];paths=("C:/app/src/a.ts",)
    for steps,finals in turns:
        ps=set()
        for st in steps:
            st=st() if callable(st) else st
            if st[0]=="run": H.note(tool_name="terminal",args=st[1],session_id="s",status="success")
            else: ps.add(st[1]);H.note(tool_name="write_file",args={"path":st[1]},session_id="s",status="success")
        for k,final in enumerate(finals):
            r=H.gate(session_id="s",attempt=k,final_response=final,changed_paths=sorted(ps) or list(paths));got.append(r["message"] if r else "")
    ok=len(got)==len(want) and all((w in g) if w else not g for w,g in zip(want,got));bad+=not ok;extra+=1
    print("ok  " if ok else "FAIL","hermes:",name,"" if ok else [g[14:100] for g in got])
W1=("edit","C:/app/src/a.ts");ON=lambda **k:(lambda:go(**k));FM="claude-fable-5-2"
no2=[W1,ON(answer=CN),W1,ON(answer=CN,name="r2.md")]
hs("round 1 no, fixed",[([W1,ON(answer=CN),W1],["Done."])],["right review"])
hs("answer is no, nothing fixed",[([W1,ON(answer=CN)],["Done."])],["CHANGES NEEDED"])
hs("round 2 no, fixed: Fable",[(no2+[W1],["Done."])],["Run the second reviewer now"])
hs("Not approved is asked once more, then passes",[(no2+[W1],[NA,NA])],["Run the second reviewer now",""])
hs("Review skipped never counts here",[(no2+[W1],["Review skipped: exact wording"])],["Run the second reviewer now"])
hs("a third Opus round does not close it",[(no2+[W1,ON(answer=OK,name="r3.md")],["Done."])],["Run the second reviewer now"])
hs("Fable approves",[(no2+[W1,ON(model=FM,answer=OK,name="r3.md")],["Done."])],[""])
hs("Fable still running",[(no2+[W1,ON(model=FM,name="r3.md")],["Waiting."])],[""])
hs("Fable says no, fixed: Fable again",[(no2+[W1,ON(model=FM,answer=CN,name="r3.md"),W1],["Done."])],["Run the second reviewer now"])
hs("Fable answered by another model",[(no2+[W1,ON(model=FM,says="claude-opus-5-6",answer=OK,name="r3.md")],["Done."])],["Another model"])
hs("fallback with the line",[(no2+[W1,ON(effort="xhigh",answer=OK,name="r3.md")],[LINE])],[""])
hs("fallback without the line",[(no2+[W1,ON(effort="xhigh",answer=OK,name="r3.md")],["Done.",LINE])],["Second reviewer could not run",""])
hs("pause after round 2, answer, fix, Opus yes: still the second reviewer",[(no2,["Not approved: paused, waiting on an answer"]*2),([W1,ON(answer=OK,name="r3.md")],["Done."])],["Run the second reviewer now","","Run the second reviewer now"])
hs("pause after round 1, answer, fix, second no: Fable",[([W1,ON(answer=CN)],["Not approved: paused, waiting on an answer"]),([W1,ON(answer=CN,name="r2.md")],["Done."])],["","Run the second reviewer now"])
hs("Not approved, then a new task: starts clean",[(no2+[W1],[NA,NA]),([W1],["Done."])],["Run the second reviewer now","","right review"])
hs("VERDICT: Fixes means changes needed",[([W1,ON(answer="Fixes (1 Must)"),W1,ON(answer="Fixes",name="r2.md"),W1],["Done."])],["Run the second reviewer now"])
hs("result file behind a shell variable",[([W1,("run",{"command":R.replace("> r.md","> $S/r.md")})],["Done."])],["full path"])
hs("same file name for both rounds",[([W1,ON(answer=CN),W1,ON(answer=CN),W1],["Done."])],["Run the second reviewer now"])
hs("result file next to the project, short name",[([W1,ON(answer=CN,form="{}"),W1,ON(answer=CN,name="r2.md",form="{}")],["Done."])],["Run the second reviewer now"])
hs("Strict project login work has no fallback",[([("edit",L),ON(model=FM,effort="xhigh",answer=CN),("edit",L),ON(effort="xhigh",answer=OK,name="r2.md")],[LINE])],["no fallback"])
hs("Strict project login, paused, then another fix: still the second reviewer",[([("edit",L)],["Not approved: paused, waiting on the second reviewer"]),([W1],["Done."])],["","strict effort"])
def gone(**k): c=go(**k);(RES/k["name"]).unlink();return c
def stale(**k):
    c=go(**k);p=RES/k["name"];p.write_text("Error: rate limit\n");os.utime(p,(1,1));return c
hs("the Fable run made no file: fallback",[(no2+[W1,lambda:gone(model=FM,name="r3.md")],["Done."])],["If the second reviewer cannot run"])
hs("the Fable run ended with an error: fallback",[(no2+[W1,lambda:stale(model=FM,name="r3.md")],["Done."])],["If the second reviewer cannot run"])
hs("two reviews at once: a yes does not hide the no",[([W1,ON(name="p1.md"),ON(answer=OK,name="p2.md"),lambda:(go(answer=CN,name="p1.md"),("edit","C:/a/temp/x"))[1]],["Done."])],["CHANGES NEEDED"])
def brief(**k): t,a=go(**k);b=RES/"brief.md";b.write_text("Last line: VERDICT: APPROVED or VERDICT: CHANGES NEEDED");a["command"]=f'echo hi > {b.as_posix()} && '+a["command"];return t,a
hs("the brief is written in the same command",[([W1,lambda:brief(answer=OK,name="r1.md")],["Done."])],[""])
hs("--help is not a review",[([W1,("run",{"command":R.replace("> r.md","--help")})],["Done."])],["right review"])
hs("after the fallback closed a review, the next first no is normal",[(no2+[W1,ON(effort="xhigh",answer=CN,name="r3.md"),W1,ON(effort="xhigh",answer=OK,name="r4.md")],[LINE]),([W1,ON(answer=CN,name="n1.md")],["Done."])],["","The last review said"])
hs("early output, then the real no arrives: it counts",[([W1,ON(answer=CN),W1,lambda:stale(name="r2.md")],["Done."]),([lambda:(go(answer=CN,name="r2.md"),("edit","C:/a/temp/x"))[1],W1],["Done."])],["VERDICT","Run the second reviewer now"])
hs("a dead run does not hide the next answer",[([W1,lambda:stale(name="d1.md"),ON(answer=OK,name="d2.md"),("edit","C:/a/temp/x")],["Done."])],[""])
hs("a run without a file does not hide the next answer",[([W1,lambda:gone(name="d1.md"),ON(answer=OK,name="d2.md"),("edit","C:/a/temp/x")],["Done."])],[""])
hs("a dead Fable run does not hide the real Fable answer",[(no2+[W1,lambda:stale(model=FM,name="d3.md"),ON(model=FM,answer=OK,name="d4.md"),("edit","C:/a/temp/x")],["Done."])],[""])
def lab(text,**k):
    """A review whose brief file starts with this text."""
    t,a=go(**k);b=RES/("brief-"+k["name"]);b.write_text(text);a["command"]=a["command"].replace("--query-file b.md",f"--query-file {b.as_posix()}");return t,a
HB="Round 1 of a new review. You are the reviewer. Read-only: change nothing, and do not start another review. First line: REVIEWER: <the exact model ID you run on>. Last line: VERDICT: APPROVED or VERDICT: CHANGES NEEDED."
L1="Read-only review, round 1 of at most 2.";L2="Round 2. Round 1 found a problem."
hs("one no each from two separate reviews is not two rounds",[([W1,lambda:lab("Trial, round 2",answer=CN,name="s1.md"),lambda:lab(L1,answer=CN,name="s2.md"),W1,lambda:lab(L2,answer=OK,name="s3.md")],["Done."])],[""])
hs("the new review still needs the second reviewer after its own second no",[([W1,lambda:lab(L1,answer=CN,name="s1.md"),lambda:lab(L1,answer=CN,name="s2.md"),W1,lambda:lab(L2,answer=CN,name="s3.md"),W1],["Done."])],["Run the second reviewer now"])
hs("a new run that never starts does not clear the count",[([W1,lambda:lab(L1,answer=CN,name="s1.md"),W1,lambda:(lab(L1,name="s2.md"),(RES/"s2.md").unlink())[0],lambda:lab(L2,answer=CN,name="s3.md"),W1],["Done."])],["Run the second reviewer now"])
hs("a second no on the old review counts, also when a new review started in between",[([W1,lambda:lab(L1,answer=CN,name="s1.md"),lambda:lab(L1,name="s2.md"),W1,lambda:lab(L2,answer=CN,name="s3.md"),W1],["Done."])],["Run the second reviewer now"])
hs("the fixed opening of a Hermes brief keeps the label readable",[([W1,lambda:lab("Trial, round 2",answer=CN,name="s1.md"),lambda:lab(HB,answer=CN,name="s2.md"),W1,lambda:lab(L2,answer=OK,name="s3.md")],["Done."])],[""])
hs("a new round 1 does not close an open review",[(no2+[W1,lambda:lab(L1,answer=OK,name="s4.md")],["Done."])],["Run the second reviewer now"])
hs("round 2 yes",[([W1,ON(answer=CN),W1,ON(answer=OK,name="r2.md")],["Done."])],[""])
# 2026-12-31: an unreviewed edit stays open until the right review of it ran or the user was told why not
P="C:/app/src/a.test.ts"
def edits(*ps):
    for p in ps: H.note(tool_name="patch",args={"path":p},session_id="s",status="success")
def ask(k,final="x",ps=(P,)): return (H.gate(session_id="s",attempt=k,final_response=final,changed_paths=list(ps)) or {}).get("message","")
def start(): return (H.remind(session_id="s") or {}).get("context","")
def end(text): return H.show(response_text=text,session_id="s") or ""
def t(name,ok):
    global bad,extra;bad+=not ok;extra+=1;print("ok  " if ok else "FAIL","hermes:",name)
def run(k): H.note(tool_name="terminal",args=k[1],session_id="s",status="success")
fresh_start();edits(P);a=ask(0);b=ask(1);c=ask(2)
t("the ask names the file, then it gives up",P in a and P in b and not c)
t("giving up adds the file to the answer",end("Done.")==f"Done.\n\nNot reviewed yet: {P}.")
H._state.clear()  # Hermes restarts
t("a new message without edits brings a reminder, also after a restart",P in start())
t("the reminder is ignored: the line is there again",P in end("Hi."))
t("paused is enough for that turn",bool(start()) and not end("Not approved: paused, waiting on you"))
t("and the next message asks again",P in start())
t("a skip in a turn without edits closes it",not end("Review skipped: small") and not start() and not end("Hi."))
edits("C:/app/src/new.ts");t("the next ask names skipped edits","new.ts. Skipped earlier" in ask(0) and P in ask(0))
fresh_start();edits(P);run(go(name="z1.md"));t("a running review is no reason to remind",not start() and not end("Waiting."))
run(go(answer=OK,name="z1.md"));t("an approval closes it",not start() and not end("Done."))
edits(P);t("an edit after the approval opens it",P in start())
fresh_start();edits(P);run(gone(name="z2.md"));t("a review that never ran does not close it","cannot find the result" in start() and P in end("x"))
fresh_start();edits(L);run(go(answer=OK,name="z3.md"));t("the wrong reviewer does not close strict work",L in start())
run(go(model=FM,effort="xhigh",answer=OK,name="z4.md"));t("the second reviewer does",not start())
fresh_start();edits(P);run(go(name="z5.md"));edits("C:/app/late.ts");go(answer=OK,name="z5.md")
m=start();t("an edit made during the review stays open","late.ts" in m and P not in m)
fresh_start();edits(P);run(go(answer=CN,name="y1.md"));edits(P);run(go(answer=CN,name="y2.md"));edits(P)
t("second reviewer needed: no extra reminder, no line before it asked",not start() and not end("Hi."))
ask(0);ask(1);t("second reviewer needed: the line after two asks","second reviewer still has to check" in end("x"))
fresh_start()
# 2027-01-01: the paused line says what is running and who acts next. The checks still read it as a pause, and no text asks for the old one.
WAIT="Not approved: paused. Nothing is running. Next: you, choose when to run it.";RUNS="Not approved: paused. A review is running now. Next: me, you do not need to do anything."
for w in (WAIT,RUNS):
    stops("new paused line: enough for now, asked again after a message",[([U,edit()],w),([U],"x")],["",RN])
    stops("new paused line: keeps the round count",[(r1(),w),([U,edit(),*again(),verdict(CN)],"Done.")],["",F])
    hs("new paused line: keeps the round count",[([W1,ON(answer=CN)],[w]),([W1,ON(answer=CN,name="r2.md")],["Done."])],["","Run the second reviewer now"])
for f in [p for d in ("claude","codex","hermes") for p in (ROOT/d).rglob("*") if p.suffix in (".py",".md")]:
    left=re.findall(r"Not approved: paused, waiting on[^\\\n]{0,30}",pathlib.Path(f).read_text(encoding="utf-8"));t(f"no text asks for the old paused line: {pathlib.Path(f).name}",not left)
print("FAILED" if bad else "ALL PASSED",len(cases)+extra+14)
