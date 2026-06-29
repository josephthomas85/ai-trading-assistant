import { TradingAppShell } from "@/components/app-shell";
import { getDashboardData } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function Home() {
  const dashboard = await getDashboardData();

  return <TradingAppShell dashboard={dashboard} />;
}
