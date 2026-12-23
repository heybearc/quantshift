import { ShellPage } from "@/components/shell-page";
import { SHELL_ROUTES } from "@/lib/routes";

export default function Page() {
  const route = SHELL_ROUTES.find((item) => item.path === "/strategies/registry/184/rollback");
  if (!route) return null;
  return <ShellPage path={route.path} title={route.title} body={route.body} />;
}
