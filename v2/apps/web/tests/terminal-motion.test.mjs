import test from "node:test";
import assert from "node:assert/strict";
import { advance, canSignal } from "../lib/terminal-motion.ts";
import { roleForEvent, stageFor, blocked } from "../lib/roles.ts";

const quote = sequence => ({ kind: "observation", sequence });
const poll = (mark, events, scope = "feed/book1") => advance(mark, scope, events, true);
const initial = poll(null, [quote(1)]);
test("initial load and duplicates stay quiet", () => {
  assert.equal(initial.cue, undefined);
  assert.equal(poll(initial.mark, [quote(1)]).cue, undefined);
});
test("two updates to the same scanner both count", () => {
  const second = poll(initial.mark, [quote(2)]);
  assert.equal(second.cue.sequence, 2);
  assert.equal(poll(second.mark, [quote(3)]).cue.sequence, 3);
});
test("late records never lower the watermark", () => {
  const latest = poll(initial.mark, [quote(4), quote(2)]);
  assert.equal(latest.cue.sequence, 4);
  assert.equal(poll(latest.mark, [quote(3)]).cue, undefined);
});
test("change of scope, reconnect and refocus establish baselines", () => {
  assert.equal(poll(initial.mark, [quote(9)], "feed/book2").cue, undefined);
  const reset = advance(initial.mark, "feed/book1", [quote(4)], false);
  assert.equal(poll(reset.mark, [quote(9)]).cue, undefined);
});
test("stale data, paused replay and reduced motion suppress cues", () => {
  assert.equal(canSignal(false,true,false,false), false);
  assert.equal(canSignal(true,false,false,false), false);
  assert.equal(canSignal(true,true,false,true), false);
  assert.equal(canSignal(true,true,false,false), true);
  assert.equal(canSignal(true,false,true,false), true);
  assert.equal(poll(initial.mark,[{...quote(2),stale:true}]).cue, undefined);
});
test("one signal for a burst, with all records retained", () => {
  const events = [quote(2), {kind:"decision",sequence:3,outcome:"rejected"}, quote(4)];
  const {cue,mark} = poll(initial.mark, events);
  assert.equal(roleForEvent(cue), "Risk monitor");
  assert.equal(stageFor(cue), "Validate");
  assert.equal(blocked(cue), true);
  assert.equal(mark.sequence,4);
  assert.equal(events.length,3);
  assert.equal(poll(mark,events).cue,undefined);
});
test("research fills, expiration and unknown events are distinct", () => {
  assert.equal(blocked({kind:"fill"}),false);
  assert.equal(stageFor({kind:"fill"}),"Record");
  assert.equal(blocked({kind:"order_expired"}),true);
  assert.equal(roleForEvent({kind:"other"}),null);
});
