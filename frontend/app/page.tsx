"use client"
import { Sidebar } from "@/components/sidebar"
import { Header } from "@/components/header"
import { KPICards } from "@/components/kpi-cards"
import { ViolationsTable } from "@/components/violations-table"
import { AnalyticsCharts } from "@/components/analytics-charts"
import { ExplainabilityTab } from "@/components/explainability-tab"
import { AuditReportTab } from "@/components/audit-report-tab"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"

export default function Dashboard() {
  return (
    <div className="flex h-screen bg-background">
      <Sidebar />

      <div className="flex-1 flex flex-col overflow-hidden">
        <Header />

        <main className="flex-1 overflow-y-auto p-6 space-y-6">
          <KPICards />

          <ViolationsTable />

          <Tabs defaultValue="analytics" className="space-y-6">
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="analytics">Analytics</TabsTrigger>
              <TabsTrigger value="explainability">Explainability</TabsTrigger>
              <TabsTrigger value="audit">Audit Report</TabsTrigger>
            </TabsList>

            <TabsContent value="analytics" className="space-y-6">
              <AnalyticsCharts />
            </TabsContent>

            <TabsContent value="explainability" className="space-y-6">
              <ExplainabilityTab />
            </TabsContent>

            <TabsContent value="audit" className="space-y-6">
              <AuditReportTab />
            </TabsContent>
          </Tabs>
        </main>
      </div>
    </div>
  )
}
