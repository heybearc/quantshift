import { OperatingGovernanceBoard } from "@/components/operating-governance-board";

export default async function Page({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <OperatingGovernanceBoard title="Registry rollback" path={`/strategies/registry/${id}/rollback`} versionId={id} />;
}
