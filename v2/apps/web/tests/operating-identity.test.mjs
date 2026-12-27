import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { identityFrom } from "../lib/operating-identity.ts";

const token = "a".repeat(43);
const cookie = "__Host-qs-session=" + token;
const env = {
  QS_GATE_BROKER_CONNECT: "1", QS_SESSION_ACTOR: "operator", QS_PAPER_WORKSPACE: "selected",
  QS_SESSION_EXPIRES_UNIX: String(Math.floor(Date.now()/1000)+60),
  QS_SESSION_SHA256: createHash("sha256").update(token).digest("hex"),
};
const request = (headers = {}, query = "") => new Request("https://example.org/" + query, {headers});
test("disconnected installation only", () => {
  assert.equal(identityFrom(request(), {}).workspace, "ws-owner");
  assert.equal(identityFrom(request(), {QS_GATE_BROKER_CONNECT: "1"}), null);
});
test("caller cannot choose an identity", () => {
  assert.equal(identityFrom(request({cookie,"x-qs-actor":"owner"}),env),null);
  assert.equal(identityFrom(request({cookie},"?workspace=other"),env),null);
});
test("expiry, wrong, absent and ambiguous cookies fail closed", () => {
  for (const value of ["",cookie+"b",cookie+"; "+cookie]) assert.equal(identityFrom(request({cookie:value}),env),null);
  assert.equal(identityFrom(request({cookie}),{...env,QS_SESSION_EXPIRES_UNIX:"1"}),null);
});
test("verified session uses only the configured binding", () => {
  assert.deepEqual(identityFrom(request({cookie}),env),{workspace:"selected",actor:"operator"});
});
