import { NextResponse } from "next/server";
import packageJson from "../../../package.json";

export function GET() {
  return NextResponse.json({
    name: "quantshift-v2",
    version: packageJson.version,
    mode: "simulation",
  });
}
